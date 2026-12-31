"""只读工具：查订单、搜订单、查物流。

一个工具只做一件事。这是 Day 16 讲过的原则，在真实项目里的收益是：
模型选错的概率大幅下降，因为工具名和描述之间没有歧义。

另外注意每个工具的 description 写法：
    什么时候用 + 返回什么 + 有什么限制
这三句话直接决定模型会不会在该用的时候选中它。工具描述写得含糊，
效果比换更强的模型还要差。
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator

from app import store
from app.context import RunContext
from app.errors import ToolError
from app.tools.base import tool


# ---------------------------------------------------------------------------
# 参数模型
# ---------------------------------------------------------------------------
# 这些类会被 pydantic 转成 JSON Schema 发给模型，字段的 description 就是给模型看的说明书。
# 校验规则（min_length / ge / le）在这里写一次，dispatch 会强制执行，
# 不依赖模型"自觉"传对。

class QueryOrderArgs(BaseModel):
    order_no: str = Field(
        min_length=1,
        max_length=32,
        description="订单号，形如 ORD20240115001",
    )

    @field_validator("order_no")
    @classmethod
    def _normalize(cls, value: str) -> str:
        """统一大小写和空格。

        模型和用户都经常写成 "ord20240115001" 或多带一个空格。
        这类问题不该浪费一次工具调用去报错 —— 在参数边界上直接归一化，
        是真实项目里最划算的容错。
        """
        return value.strip().upper()


class SearchOrdersArgs(BaseModel):
    keyword: str = Field(
        min_length=1,
        max_length=50,
        description="搜索关键词，可以是订单号片段，也可以是商品名称片段",
    )
    limit: int = Field(
        default=5,
        ge=1,
        le=20,
        description="最多返回几条结果，默认 5",
    )


class QueryLogisticsArgs(BaseModel):
    order_no: str = Field(
        min_length=1,
        max_length=32,
        description="要查询物流的订单号",
    )

    @field_validator("order_no")
    @classmethod
    def _normalize(cls, value: str) -> str:
        return value.strip().upper()


# ---------------------------------------------------------------------------
# 权限校验：只读工具复用的同一段逻辑
# ---------------------------------------------------------------------------

def require_own_order(ctx: RunContext, order_no: str) -> dict[str, Any]:
    """确认订单存在、且属于当前用户，返回订单数据。

    为什么单独抽一个函数：
    "查订单"和"验归属"必须在代码上绑死。否则迟早有人复制了一段查询逻辑，
    却忘了加归属判断 —— 这就是线上越权事故最常见的成因。

    返回的错误文案刻意同时覆盖两种情况（不存在 / 不属于你），
    这样攻击者没法通过错误信息的差异来枚举别人的订单号是否存在。
    """
    order = store.get_order(ctx.tenant_id, order_no)
    if order is None:
        raise ToolError(
            "ORDER_NOT_FOUND",
            f"未找到订单 {order_no}，请确认订单号是否正确。",
        )

    owner = store.get_order_owner(ctx.tenant_id, order_no)
    if owner != ctx.user_id:
        raise ToolError(
            "ORDER_NOT_FOUND",
            f"未找到订单 {order_no}，请确认订单号是否正确。",
            retryable=False,
        )

    return order


# ---------------------------------------------------------------------------
# 工具定义
# ---------------------------------------------------------------------------

@tool(
    name="query_order",
    description=(
        "按订单号查询订单详情，返回商品、金额、订单状态和物流单号。"
        "当用户给出订单号并要求查询订单状态、金额、商品信息时使用。"
        "只能查询当前登录用户本人的订单，查不到时不要猜测，直接告诉用户核对订单号。"
    ),
    args_model=QueryOrderArgs,
    needs_ctx=True,          # 需要 tenant_id / user_id 做租户和归属校验
)
def query_order(ctx: RunContext, args: QueryOrderArgs) -> dict[str, Any]:
    return require_own_order(ctx, args.order_no)


@tool(
    name="search_orders",
    description=(
        "在当前用户的订单里按关键词模糊搜索，返回最近若干条订单摘要。"
        "当用户说不清订单号，只记得商品名称或订单号片段时使用。"
        "搜索结果按时间倒序，最多 20 条。"
    ),
    args_model=SearchOrdersArgs,
    needs_ctx=True,
)
def search_orders(ctx: RunContext, args: SearchOrdersArgs) -> dict[str, Any]:
    # 注意这里的三个过滤条件缺一不可：
    # tenant_id 隔离不同公司，user_id 隔离同一公司的不同用户，关键词才是业务过滤。
    rows = store.search_orders(
        tenant_id=ctx.tenant_id,
        user_id=ctx.user_id,
        keyword=args.keyword,
        limit=args.limit,
    )
    if not rows:
        # 搜不到不一定是错误，但明确告诉模型"确实没有"，
        # 能有效阻止它继续换关键词反复搜索。
        return {"orders": [], "hint": "没有匹配的订单，可以换个关键词，或让用户提供完整订单号。"}
    return {"orders": rows, "count": len(rows)}


@tool(
    name="query_logistics",
    description=(
        "查询某个订单的物流信息，返回承运商、运单号、最新物流状态。"
        "当用户问'我的快递到哪了''什么时候发货'时使用。"
        "未发货的订单没有运单号，此时应告知用户订单尚未发货。"
    ),
    args_model=QueryLogisticsArgs,
    needs_ctx=True,
)
def query_logistics(ctx: RunContext, args: QueryLogisticsArgs) -> dict[str, Any]:
    order = require_own_order(ctx, args.order_no)

    if not order["tracking_no"]:
        # 业务上"还没发货"不是异常，但模型必须知道该说什么，
        # 所以用结构化字段而不是 error 来表达，避免它误判成系统故障。
        return {
            "order_no": order["order_no"],
            "shipped": False,
            "status_text": order["status_text"],
            "message": "该订单尚未发货，暂时没有物流单号。",
        }

    return {
        "order_no": order["order_no"],
        "shipped": True,
        "carrier": order["carrier"],
        "tracking_no": order["tracking_no"],
        "status_text": order["status_text"],
        # 真实项目这里会再调一次承运商的物流轨迹接口。
        # 本项目只到"运单号 + 订单状态"这一层，避免伪造不存在的轨迹数据。
        "message": "详细轨迹请凭运单号到承运商官网查询。",
    }
