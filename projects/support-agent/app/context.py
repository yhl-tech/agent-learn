"""请求上下文：谁在问、属于哪个租户、这次调用是第几步。

这个文件解决的问题是 Agent 安全里最容易被忽略的一条：

    **模型能看到的参数，一定是它能伪造的参数。**

所以 tenant_id / user_id / trace_id 这类身份信息，绝对不能出现在工具的参数
JSON Schema 里 —— 否则模型一句 "tenant_id 传 t_other" 就能越权查别人的数据。

正确做法（本项目的做法）：
    身份从服务端的鉴权结果里来 → 封装进 RunContext → 由 dispatch 注入给工具函数，
    模型的参数里完全没有这些字段。

学员可以对照 tools/base.py 里的 dispatch() 看注入过程，
以及 tests/test_dispatch.py 里"schema 里不含 tenant_id"的断言。
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, replace
from datetime import datetime, timezone


def new_trace_id() -> str:
    """一次请求一个 trace_id，用来把所有日志串起来。"""
    return uuid.uuid4().hex[:16]


def new_id(prefix: str) -> str:
    """生成带前缀的业务单号，例如 RF20240115103000a1b2c3。"""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"{prefix}{stamp}{uuid.uuid4().hex[:6]}"


@dataclass(frozen=True)
class RunContext:
    """一次 Agent 调用的不可变上下文。

    frozen=True 有两个好处：
    1. 工具函数没法偷偷改掉 tenant_id 去做跨租户操作；
    2. 需要"派生"一个新上下文时（比如补上 tool_call_id），
       只能用 dataclasses.replace() 生成新对象，语义清晰。
    """

    tenant_id: str
    user_id: str
    conversation_id: str
    trace_id: str = ""

    # 当前正在执行的这一次工具调用的 ID，由 dispatch 在调用前填进来。
    # 工具层有时候需要它（比如做日志关联），但多数幂等键不该用它，原因见 refund_tools.py。
    tool_call_id: str = ""

    def with_tool_call(self, tool_call_id: str) -> "RunContext":
        """派生一个带 tool_call_id 的新上下文，不改原对象。"""
        return replace(self, tool_call_id=tool_call_id)
