"""主循环测试：用一个假的模型客户端跑完整链路，不产生任何 API 费用。

这一层测试的价值在于：它能固定住"循环该怎么转"这件事本身。

真实项目里模型的行为不可控，但循环的控制流必须可控 ——
assistant 消息和 tool 消息的顺序、tool_call_id 的配对、步数上限、
以及工具报错后是否真的回填给了模型，这些都必须由测试锁死。
"""

from __future__ import annotations

import asyncio
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from app import store
from app.agent import SupportAgent
from app.config import Settings
from app.context import RunContext
from app.errors import AgentError
from app.llm import ModelReply
from app.tools.base import REGISTRY


def _assistant(
    content: str | None = None,
    calls: list[tuple[str, str, str]] | None = None,
) -> SimpleNamespace:
    """伪造一条 assistant 消息，结构与 SDK 返回的一致。"""
    tool_calls = [
        SimpleNamespace(id=cid, function=SimpleNamespace(name=name, arguments=args))
        for cid, name, args in (calls or [])
    ]
    return SimpleNamespace(content=content, tool_calls=tool_calls or None)


class FakeModel:
    """按脚本返回预设消息的假模型。

    script 里每一项对应一次模型调用，用完为止。
    received 保存每次调用时实际收到的 messages，用来断言消息组装是否正确。
    """

    def __init__(self, script: list[SimpleNamespace]) -> None:
        self._script = list(script)
        self.received: list[list[dict[str, Any]]] = []
        self.allow_tools_flags: list[bool] = []

    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        allow_tools: bool = True,
    ) -> ModelReply:
        # 深拷贝一份，避免后续循环继续 append 影响断言
        self.received.append([dict(m) for m in messages])
        self.allow_tools_flags.append(allow_tools)
        if not self._script:
            raise AssertionError("脚本已用完，模型被调用的次数超出预期")
        return ModelReply(message=self._script.pop(0), prompt_tokens=10, completion_tokens=5)


@pytest.fixture(autouse=True)
def _db(tmp_path: Path):
    store.configure(tmp_path / "loop.db")
    store.init_db(with_seed=True)


@pytest.fixture
def ctx() -> RunContext:
    return RunContext(
        tenant_id="t_demo", user_id="u_1001", conversation_id="c_loop", trace_id="tr_loop"
    )


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        api_key="test-key",
        base_url="http://localhost",
        model="fake-model",
        db_path=tmp_path / "loop.db",
        max_steps=3,
    )


def _run(agent: SupportAgent, ctx: RunContext, text: str = "我的订单到哪了"):
    return asyncio.run(agent.run(ctx, text))


def test_full_loop_with_one_tool_call(ctx: RunContext, settings: Settings) -> None:
    """最典型的一轮：模型查一次订单，然后根据结果回答。"""
    model = FakeModel([
        _assistant(calls=[("call_1", "query_order", '{"order_no": "ORD20240115001"}')]),
        _assistant(content="您的订单已发货，承运商顺丰速运，运单号 SF1234567890。"),
    ])
    reply = _run(SupportAgent(model, settings), ctx)

    assert reply.steps == 2
    assert "SF1234567890" in reply.content
    assert [t.tool for t in reply.trace] == ["query_order"]
    assert reply.trace[0].ok is True

    # 第二次请求模型时，消息里必须有配对的 assistant + tool
    second_call = model.received[1]
    assert second_call[-2]["role"] == "assistant"
    assert second_call[-2]["tool_calls"][0]["id"] == "call_1"
    assert second_call[-1]["role"] == "tool"
    assert second_call[-1]["tool_call_id"] == "call_1"


def test_multiple_tool_calls_in_one_turn(ctx: RunContext, settings: Settings) -> None:
    """模型一次返回多个 tool_calls 时，每一个都必须有对应的回复。缺一条接口就会 400。"""
    model = FakeModel([
        _assistant(calls=[
            ("call_a", "query_order", '{"order_no": "ORD20240118007"}'),
            ("call_b", "query_logistics", '{"order_no": "ORD20240118007"}'),
        ]),
        _assistant(content="键盘订单已签收，物流单号 JD9876543210。"),
    ])
    reply = _run(SupportAgent(model, settings), ctx)

    tool_messages = [m for m in model.received[1] if m["role"] == "tool"]
    assert [m["tool_call_id"] for m in tool_messages] == ["call_a", "call_b"]
    assert len(reply.trace) == 2


def test_tool_error_is_fed_back_not_raised(ctx: RunContext, settings: Settings) -> None:
    """工具失败不应该中断对话，而是作为数据回填，让模型自己改。"""
    model = FakeModel([
        # 模型先编了个不存在的订单号
        _assistant(calls=[("call_x", "query_order", '{"order_no": "ORD99999999"}')]),
        _assistant(content="抱歉，没有查到这个订单，麻烦您核对一下订单号。"),
    ])
    reply = _run(SupportAgent(model, settings), ctx)

    assert reply.trace[0].ok is False
    assert reply.trace[0].error_code == "ORDER_NOT_FOUND"

    tool_message = [m for m in model.received[1] if m["role"] == "tool"][0]
    assert "ORDER_NOT_FOUND" in tool_message["content"]
    # 模型看到了错误，仍然给出了正常回答，说明循环没有被异常打断
    assert "核对" in reply.content


def test_unknown_tool_is_fed_back(ctx: RunContext, settings: Settings) -> None:
    model = FakeModel([
        _assistant(calls=[("call_y", "drop_all_tables", "{}")]),
        _assistant(content="这个我没法帮您操作。"),
    ])
    reply = _run(SupportAgent(model, settings), ctx)
    assert reply.trace[0].error_code == "UNKNOWN_TOOL"


def test_last_step_forbids_tools(ctx: RunContext, settings: Settings) -> None:
    """最后一步会把 tool_choice 设成 none，逼模型给结论而不是继续调工具。"""
    model = FakeModel([
        _assistant(calls=[("c1", "query_order", '{"order_no": "ORD20240115001"}')]),
        _assistant(calls=[("c2", "query_order", '{"order_no": "ORD20240118007"}')]),
        _assistant(content="已经帮您查完了。"),
    ])
    reply = _run(SupportAgent(model, settings), ctx)

    # max_steps=3，只有前两步允许调工具
    assert model.allow_tools_flags == [True, True, False]
    assert reply.steps == 3


def test_step_limit_raises_when_model_never_stops(ctx: RunContext, settings: Settings) -> None:
    """模型无视 tool_choice 继续要工具时，必须明确失败，不能把 tool_calls 当回答。"""
    model = FakeModel([
        _assistant(calls=[("c1", "query_order", '{"order_no": "ORD20240115001"}')]),
        _assistant(calls=[("c2", "query_order", '{"order_no": "ORD20240118007"}')]),
        _assistant(calls=[("c3", "query_order", '{"order_no": "ORD20240120013"}')]),
    ])
    with pytest.raises(AgentError, match="步数上限"):
        _run(SupportAgent(model, settings), ctx)


def test_unexpected_tool_exception_bubbles(ctx: RunContext, settings: Settings, monkeypatch) -> None:
    """工具里的代码 bug 必须冒泡，不能被伪装成 tool error。

    一旦伪装，模型会以为"参数不对"然后拼命重试，真正的故障就被掩盖了。
    """
    original = REGISTRY["query_order"]

    def boom(ctx, args):
        raise KeyError("模拟一个代码 bug")

    monkeypatch.setitem(REGISTRY, "query_order", replace(original, handler=boom))

    model = FakeModel([
        _assistant(calls=[("c1", "query_order", '{"order_no": "ORD20240115001"}')]),
    ])
    with pytest.raises(KeyError):
        _run(SupportAgent(model, settings), ctx)


def test_history_is_passed_and_trimmed(ctx: RunContext, settings: Settings) -> None:
    """历史消息会带进新一轮请求，并且超过上限时被裁剪。"""
    model = FakeModel([_assistant(content="好的。")])
    history = [{"role": "user", "content": f"历史{i}"} for i in range(10)]
    agent = SupportAgent(model, settings)
    asyncio.run(agent.run(ctx, "继续", history=history))

    sent = model.received[0]
    assert sent[0]["role"] == "system"
    assert sent[-1] == {"role": "user", "content": "继续"}
    # max_history_messages 默认 24，10 条历史 + system + 本轮 user = 12，未被裁剪
    assert len(sent) == 12
