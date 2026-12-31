"""写操作工具：提交退款。

这是整个项目里唯一一个有副作用的工具，所以它比只读工具多做了三件事：

    1. 金额上限：超过阈值不自动处理，转人工；
    2. 幂等键：模型重试、用户刷新、网关重发都不会产生两笔退款；
    3. 越权与状态校验：在 store.create_refund() 里和写入放在同一个事务内。

写操作是 Agent 落地时风险最高的一环。只读工具出错最多是答错话，
写工具出错是真金白银，所以这部分的校验密度要明显高于其它地方。
"""

from __future__ import annotations

import hashlib
from typing import Any

from pydantic import BaseModel, Field, field_validator

from app import store
from app.context import RunContext
from app.errors import ToolError
from app.tools.base import tool
from app.tools.order_tools import require_own_order

# 单笔自动退款上限（元）。超过就转人工。
# 真实项目里这个值来自配置中心或后台策略，这里用模块级变量 + configure() 模拟，
# 好处是工具函数保持 "fn(ctx, args)" 的干净签名，测试里也能随时改。
_auto_limit_yuan: float = 200.0


def configure(limit_yuan: float) -> None:
    """服务启动时调用，注入业务策略。"""
    global _auto_limit_yuan
    if limit_yuan <= 0:
        raise ValueError("自动退款上限必须大于 0")
    _auto_limit_yuan = float(limit_yuan)


class CreateRefundArgs(BaseModel):
    order_no: str = Field(
        min_length=1,
        max_length=32,
        description="要退款的订单号，形如 ORD20240115001",
    )
    amount_yuan: float = Field(
        gt=0,
        le=100000,
        description="退款金额，单位元，最多两位小数，例如 99.5",
    )
    reason: str = Field(
        min_length=4,
        max_length=200,
        description="退款原因，需要具体，例如「收到的杯子有划痕」，不要只写「不想要了」",
    )

    @field_validator("order_no")
    @classmethod
    def _normalize_order_no(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("reason")
    @classmethod
    def _normalize_reason(cls, value: str) -> str:
        return value.strip()


def _idempotency_key(
    *, ctx: RunContext, order_no: str, amount_cents: int, reason: str
) -> str:
    """构造幂等键。

    这里有一个非常容易踩错的点：**不要直接拿 tool_call_id 当幂等键**。

    因为模型每次重试都会生成一个新的 tool_call_id。如果用它做键，
    用户说"确认退款"→模型调两次工具→就会产生两笔退款，幂等完全失效。

    正确的做法是**用业务语义构造稳定的键**：同一租户 + 同一会话 + 同一订单 +
    同一金额 + 同一原因，无论调用几次，都是同一笔业务意图。

    带上 conversation_id 是为了区分"同一个用户在不同会话里再次申请"，
    这种情况下业务上应该允许新开一笔。
    """
    raw = "|".join(
        [ctx.tenant_id, ctx.conversation_id, order_no, str(amount_cents), reason]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@tool(
    name="create_refund",
    description=(
        "为指定订单提交退款申请，退款进入审核流程，返回退款单号和处理状态。"
        "调用前必须先向用户复述订单号、退款金额和原因，并得到用户明确同意。"
        "同一订单多次调用不会重复退款；如果用户还要再退，必须先确认剩余可退金额。"
    ),
    args_model=CreateRefundArgs,
    needs_ctx=True,
    side_effect=True,        # 标记为写操作：引擎不会把它和别的工具并发执行
)
def create_refund(ctx: RunContext, args: CreateRefundArgs) -> dict[str, Any]:
    # 1) 先确认订单存在且属于当前用户，拿到订单信息用于后续校验
    order = require_own_order(ctx, args.order_no)

    # 2) 金额换算：对外用"元"，对内一律用"分"
    #    浮点数做钱的运算会出现 0.1 + 0.2 != 0.3 这类误差，
    #    所以在进入业务逻辑的第一时间就转成整数分，之后的比较和累加都是整数。
    amount_cents = round(args.amount_yuan * 100)

    # 3) 自动处理上限：超阈值不走自动流程，明确告诉模型"别再试了，转人工"
    if args.amount_yuan > _auto_limit_yuan:
        raise ToolError(
            "REFUND_NEEDS_HUMAN",
            f"本次退款 {args.amount_yuan:.2f} 元超过自动处理上限 "
            f"{_auto_limit_yuan:.2f} 元，已转人工审核。请告知用户会有专员在 1 个工作日内联系，"
            f"不要重复尝试提交。",
            retryable=False,
        )

    # 4) 提交。金额上限、剩余可退额、订单状态等校验都在 store 的事务里完成，
    #    这样并发请求不会同时通过校验造成超额退款。
    refund = store.create_refund(
        tenant_id=ctx.tenant_id,
        user_id=ctx.user_id,
        order_no=order["order_no"],
        amount_cents=amount_cents,
        reason=args.reason,
        idempotency_key=_idempotency_key(
            ctx=ctx,
            order_no=order["order_no"],
            amount_cents=amount_cents,
            reason=args.reason,
        ),
    )

    # 5) 在返回里补上剩余可退金额，让模型能自然地回答"还能退多少"，
    #    不用再多调一次工具 —— 少一次调用就少一次出错机会，也省钱。
    refunds = store.list_refunds(ctx.tenant_id, order["order_no"])
    refunded_total = sum(item["amount_yuan"] for item in refunds if item["status"] != "rejected")
    refund["order_amount_yuan"] = order["amount_yuan"]
    refund["remaining_refundable_yuan"] = round(order["amount_yuan"] - refunded_total, 2)
    return refund
