"""离线测试：完全不调用大模型，只测最该测的那一层。

为什么这样测：

    模型的"选得对不对"属于 eval 的事，需要真实调用、需要数据集、成本高。
    但"模型选对了工具之后，我们执行得对不对"是纯逻辑，必须用单测锁死 ——
    线上越权、重复退款、参数校验失效这些事故，全都发生在这一层。

所以下面所有用例都直接构造 ToolCall，绕过模型。
这也是上一轮讲的"dispatch 层应该是纯函数、好测"的落地版本。
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import store
from app.agent import _fit_history
from app.context import RunContext
from app.errors import ToolError
from app.tools import REGISTRY, ToolCall, all_schemas, dispatch
from app.tools import refund_tools
from app.tools.refund_tools import _idempotency_key


@pytest.fixture(autouse=True)
def _db(tmp_path: Path):
    """每个测试用独立的临时数据库，互不影响。"""
    store.configure(tmp_path / "test.db")
    store.init_db(with_seed=True)
    refund_tools.configure(200.0)
    yield


@pytest.fixture
def ctx() -> RunContext:
    return RunContext(
        tenant_id="t_demo",
        user_id="u_1001",
        conversation_id="c_test_001",
        trace_id="trace_test",
    )


def call(name: str, **args) -> ToolCall:
    """构造一次工具调用请求。

    注意 arguments 是 JSON **字符串**，和模型真实返回的结构一致。
    如果这里图省事直接传 dict，测试就永远测不到"模型给了个坏 JSON"这条路径。
    """
    return ToolCall(id="call_001", name=name, arguments=json.dumps(args, ensure_ascii=False))


# ---------------------------------------------------------------------------
# schema 生成
# ---------------------------------------------------------------------------

def test_all_tools_registered() -> None:
    assert set(REGISTRY) == {"query_order", "search_orders", "query_logistics", "create_refund"}


def test_schema_never_exposes_identity_fields() -> None:
    """最重要的一条断言：身份字段绝不能出现在模型能填的参数里。

    一旦 tenant_id 出现在 schema 中，模型就可以被诱导去填别的租户，
    提示词写得再好也拦不住。
    """
    for schema in all_schemas():
        params = json.dumps(schema["function"]["parameters"], ensure_ascii=False)
        for forbidden in ("tenant_id", "user_id", "trace_id", "conversation_id"):
            assert forbidden not in params, f"{schema['function']['name']} 泄露了 {forbidden}"


def test_schema_is_valid_function_definition() -> None:
    for schema in all_schemas():
        assert schema["type"] == "function"
        fn = schema["function"]
        assert fn["name"] and fn["description"]
        assert fn["parameters"]["type"] == "object"


# ---------------------------------------------------------------------------
# dispatch：模型胡来的各种方式
# ---------------------------------------------------------------------------

def test_unknown_tool_is_rejected(ctx: RunContext) -> None:
    payload = dispatch(call("delete_database"), ctx)
    assert payload["error"]["code"] == "UNKNOWN_TOOL"
    assert payload["error"]["retryable"] is False


def test_bad_json_arguments(ctx: RunContext) -> None:
    payload = dispatch(ToolCall(id="c1", name="query_order", arguments="{not json"), ctx)
    assert payload["error"]["code"] == "BAD_ARGUMENTS_JSON"


def test_arguments_must_be_object(ctx: RunContext) -> None:
    payload = dispatch(ToolCall(id="c1", name="query_order", arguments='["ORD1"]'), ctx)
    assert payload["error"]["code"] == "BAD_ARGUMENTS_TYPE"


def test_missing_required_argument(ctx: RunContext) -> None:
    payload = dispatch(ToolCall(id="c1", name="query_order", arguments="{}"), ctx)
    assert payload["error"]["code"] == "INVALID_ARGUMENTS"
    # 错误信息里要包含字段名，模型才知道该补哪个参数
    assert "order_no" in payload["error"]["message"]


def test_out_of_range_argument(ctx: RunContext) -> None:
    payload = dispatch(call("search_orders", keyword="杯子", limit=999), ctx)
    assert payload["error"]["code"] == "INVALID_ARGUMENTS"


def test_argument_is_normalized(ctx: RunContext) -> None:
    """大小写和空格的容错在参数模型里做掉，不浪费一次模型往返。"""
    payload = dispatch(call("query_order", order_no="  ord20240115001 "), ctx)
    assert "error" not in payload
    assert payload["data"]["order_no"] == "ORD20240115001"


# ---------------------------------------------------------------------------
# 业务路径
# ---------------------------------------------------------------------------

def test_query_order_success(ctx: RunContext) -> None:
    payload = dispatch(call("query_order", order_no="ORD20240115001"), ctx)
    assert payload["data"]["status_text"] == "已发货"
    assert payload["data"]["amount_yuan"] == 129.0


def test_query_other_users_order_is_blocked(ctx: RunContext) -> None:
    """ORD20240122009 属于 u_2002，当前是 u_1001。

    这里刻意断言返回的是 ORDER_NOT_FOUND 而不是 FORBIDDEN：
    错误信息不能泄露"这个订单确实存在，只是不属于你"。
    """
    payload = dispatch(call("query_order", order_no="ORD20240122009"), ctx)
    assert payload["error"]["code"] == "ORDER_NOT_FOUND"


def test_cross_tenant_is_blocked(ctx: RunContext) -> None:
    other_tenant = RunContext(
        tenant_id="t_other", user_id="u_1001", conversation_id="c2", trace_id="t2"
    )
    payload = dispatch(call("query_order", order_no="ORD20240115001"), other_tenant)
    assert payload["error"]["code"] == "ORDER_NOT_FOUND"


def test_logistics_without_tracking_no(ctx: RunContext) -> None:
    payload = dispatch(call("query_logistics", order_no="ORD20240120013"), ctx)
    assert payload["data"]["shipped"] is False


def test_create_refund_success(ctx: RunContext) -> None:
    payload = dispatch(
        call("create_refund", order_no="ORD20240118007", amount_yuan=100, reason="键盘有划痕"),
        ctx,
    )
    assert payload["data"]["status"] == "processing"
    assert payload["data"]["remaining_refundable_yuan"] == 358.0


def test_create_refund_is_idempotent(ctx: RunContext) -> None:
    """同样的业务请求提交两次，只产生一笔退款。

    这是"模型重试 / 用户刷新 / 网关重发"都能扛住的唯一正确做法。
    """
    args = dict(order_no="ORD20240118007", amount_yuan=100, reason="键盘有划痕")

    first = dispatch(call("create_refund", **args), ctx)["data"]
    second = dispatch(call("create_refund", **args), ctx)["data"]

    assert first["deduplicated"] is False
    assert second["deduplicated"] is True
    assert first["refund_no"] == second["refund_no"]
    assert len(store.list_refunds(ctx.tenant_id, "ORD20240118007")) == 1


def test_idempotency_key_does_not_depend_on_tool_call_id(ctx: RunContext) -> None:
    """幂等键必须由业务语义决定，不能拿 tool_call_id 拼。

    模型每次重试都会生成新的 tool_call_id，如果用它做键，幂等就形同虚设。
    """
    key_one = _idempotency_key(
        ctx=ctx.with_tool_call("call_A"),
        order_no="ORD1",
        amount_cents=100,
        reason="坏了",
    )
    key_two = _idempotency_key(
        ctx=ctx.with_tool_call("call_B"),
        order_no="ORD1",
        amount_cents=100,
        reason="坏了",
    )
    assert key_one == key_two


def test_refund_cannot_exceed_remaining(ctx: RunContext) -> None:
    # ORD20240120013 总价 39.90
    dispatch(call("create_refund", order_no="ORD20240120013", amount_yuan=30, reason="少发一件"), ctx)
    payload = dispatch(
        call("create_refund", order_no="ORD20240120013", amount_yuan=30, reason="再退一次"), ctx
    )
    assert payload["error"]["code"] == "REFUND_EXCEEDS_LIMIT"


def test_refund_over_auto_limit_goes_to_human(ctx: RunContext) -> None:
    payload = dispatch(
        call("create_refund", order_no="ORD20240118007", amount_yuan=250, reason="整单退款"),
        ctx,
    )
    assert payload["error"]["code"] == "REFUND_NEEDS_HUMAN"
    # retryable=False 告诉模型"别再试了"
    assert payload["error"]["retryable"] is False


def test_refund_on_closed_order(ctx: RunContext) -> None:
    with store._connect() as conn:  # noqa: SLF001  测试里直接改数据，模拟状态流转
        conn.execute("UPDATE orders SET status = 'closed' WHERE order_no = 'ORD20240115001'")
    payload = dispatch(
        call("create_refund", order_no="ORD20240115001", amount_yuan=10, reason="不想要了"), ctx
    )
    assert payload["error"]["code"] == "ORDER_CLOSED"


# ---------------------------------------------------------------------------
# 历史裁剪
# ---------------------------------------------------------------------------

def test_fit_history_keeps_short_history() -> None:
    history = [{"role": "user", "content": "你好"}]
    assert _fit_history(history, 10) == history


def test_fit_history_drops_orphan_tool_messages() -> None:
    """截断后不能以 role=tool 开头。

    否则接口会报"tool 消息没有对应的 assistant tool_calls"，
    这是一个非常常见的低级线上事故。
    """
    history = [
        {"role": "user", "content": "q1"},
        {"role": "assistant", "content": "", "tool_calls": [{"id": "a"}]},
        {"role": "tool", "tool_call_id": "a", "content": "{}"},
        {"role": "tool", "tool_call_id": "b", "content": "{}"},
        {"role": "assistant", "content": "a1"},
    ]
    kept = _fit_history(history, 3)
    assert kept[0]["role"] == "assistant"
    assert kept[-1]["content"] == "a1"


def test_tool_error_payload_shape() -> None:
    """ToolError 的 payload 结构要稳定，模型和前端都依赖这个契约。"""
    payload = ToolError("X", "说明").to_payload()
    assert set(payload["error"]) == {"code", "message", "retryable"}
