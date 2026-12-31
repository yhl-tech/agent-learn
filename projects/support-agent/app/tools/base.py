"""工具层的基础设施：注册表 + 参数校验 + 调度。

这是整个项目最核心的一个文件。它只做四件事，但每一件都直接决定线上稳定性：

    1. 用一份定义同时产出"给模型看的 schema" 和 "给自己用的校验器"；
    2. 把模型的 tool_call 解析成可信的参数对象；
    3. 把服务端上下文（租户、用户）注入进去 —— 模型碰不到这些字段；
    4. 把可预期的业务失败转成 JSON 回填给模型，让它自己修正。

对照 python-agent-learning 里的 Day 15/17/18/19：
    Day 15 的 dispatch_tool_call  ≈ 本文件 dispatch()
    Day 17 的 Tool dataclass      ≈ 本文件 Tool
    Day 18 的入参校验              ≈ 本文件 args_model.model_validate()
    Day 19 的错误分层              ≈ ToolError + 「其它异常不捕获」
区别只有一点：那边是脚本写死调用哪个工具，这里是模型决定。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from app.context import RunContext
from app.errors import ToolError


@dataclass(frozen=True)
class Tool:
    """一个工具的完整定义。

    关键设计：描述（给模型看）和实现（给程序用）绑在同一个对象上。
    如果像很多练习那样把 schema 写在 A 处、函数写在 B 处，
    改参数时忘了同步另一处，线上就会出现"模型按新参数传、函数按旧参数收"的错位。
    """

    name: str
    description: str
    # Pydantic 模型：既用于生成 JSON Schema，也用于运行时校验入参。
    args_model: type[BaseModel]
    handler: Callable[..., Any]

    # True 表示这个工具需要 RunContext（要读 tenant_id / user_id）。
    # 需要上下文的工具，handler 签名是 fn(ctx, args)；否则是 fn(args)。
    needs_ctx: bool = False

    # 是否会产生副作用（写数据库、发短信、扣款）。
    # 引擎据此决定能不能并发执行，也用于审计日志分级。
    side_effect: bool = False

    def schema(self) -> dict[str, Any]:
        """生成 OpenAI 兼容的 tools 定义。

        用 pydantic 自动生成，而不是手写一份 JSON Schema：
        手写的那份几乎必然和校验逻辑漂移，而且字段改名时编译器不会提醒你。
        """
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": _strip_titles(self.args_model.model_json_schema()),
            },
        }


def _strip_titles(node: Any) -> Any:
    """递归删掉 pydantic 生成的 "title" 字段。

    pydantic 会为每个模型和字段加 title，这些内容对模型理解参数毫无帮助，
    却会让 schema 体积膨胀 30% 左右 —— schema 每次请求都要发给模型，是要花钱的。
    """
    if isinstance(node, dict):
        return {k: _strip_titles(v) for k, v in node.items() if k != "title"}
    if isinstance(node, list):
        return [_strip_titles(item) for item in node]
    return node


# 全局注册表：模块 import 时通过装饰器自动填充。
REGISTRY: dict[str, Tool] = {}


def tool(
    *,
    name: str,
    description: str,
    args_model: type[BaseModel],
    needs_ctx: bool = False,
    side_effect: bool = False,
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """工具注册装饰器。

    用装饰器而不是维护一张 list，好处是"函数定义在哪，就在哪注册"，
    新增工具只需要动一个文件，不可能忘记登记。
    """

    def register(handler: Callable[..., Any]) -> Callable[..., Any]:
        if name in REGISTRY:
            # 同名工具会静默覆盖，是那种上线后极难排查的问题，所以启动就炸掉。
            raise ValueError(f"工具名重复注册：{name}")
        REGISTRY[name] = Tool(
            name=name,
            description=description,
            args_model=args_model,
            handler=handler,
            needs_ctx=needs_ctx,
            side_effect=side_effect,
        )
        return handler

    return register


def all_schemas() -> list[dict[str, Any]]:
    """一次性取出所有工具的 schema，供模型每轮请求使用。"""
    return [t.schema() for t in REGISTRY.values()]


# ---------------------------------------------------------------------------
# 调度
# ---------------------------------------------------------------------------

# frozen=True：ToolCall 记录的是"模型提出了什么请求"这个既成事实，
# 下游（dispatch / trace / 测试）都不该改写它。否则日志里记的参数
# 和实际执行的参数可能不是同一份，线上出问题就没法复盘。
# 副作用：frozen 会自动生成 __hash__，而普通 dataclass 是不可哈希的。
@dataclass(frozen=True)
class ToolCall:
    """从模型响应里抽出来的、与厂商 SDK 解耦的调用请求。

    为什么单独定义：下游的 dispatch / 测试 / trace 都只依赖这个结构，
    以后从 OpenAI 换成别的 SDK，只需要改一处转换代码。

    arguments 的类型是 str 而不是 dict —— 这是必须记住的细节：
    模型返回的工具参数是**一段 JSON 字符串**，而且经常不合语法。
    """

    id: str
    name: str
    arguments: str


def dispatch(call: ToolCall, ctx: RunContext) -> dict[str, Any]:
    """执行一次工具调用，永远返回一个可 JSON 序列化的 dict。

    这个函数是整个 Agent 的"执行边界"，所以它必须扛住模型的一切胡来：
    工具名不存在、参数不是合法 JSON、参数缺字段、类型不对、值越界……

    返回值约定：
        成功 → {"data": {...}}
        失败 → {"error": {"code": ..., "message": ..., "retryable": ...}}

    为什么失败也要返回而不是抛异常：
        抛异常会中断整轮对话，模型再也没有机会"看到错误 → 改参数 → 重试"。
        但这也意味着不能把代码 bug 混进来 —— 见文件末尾的说明。
    """
    # --- 1. 工具名白名单 ---
    registered = REGISTRY.get(call.name)
    if registered is None:
        # 不抛出候选列表，避免把内部工具清单泄露给模型/攻击者。
        return ToolError(
            "UNKNOWN_TOOL",
            f"不存在名为 {call.name} 的工具，请只使用已提供的工具。",
            retryable=False,
        ).to_payload()

    # --- 2. 解析 JSON 字符串 ---
    try:
        raw_args = json.loads(call.arguments or "{}")
    except json.JSONDecodeError as exc:
        return ToolError(
            "BAD_ARGUMENTS_JSON",
            f"工具参数不是合法 JSON（{exc.msg}），请重新生成合法的 JSON 对象。",
        ).to_payload()

    if not isinstance(raw_args, dict):
        return ToolError(
            "BAD_ARGUMENTS_TYPE",
            "工具参数必须是一个 JSON 对象，而不是数组或标量。",
        ).to_payload()

    # --- 3. Pydantic 校验：类型、必填、范围、正则都在这一步 ---
    try:
        args = registered.args_model.model_validate(raw_args)
    except ValidationError as exc:
        # 把校验错误压成模型能读懂的一句话，而不是把整段 pydantic 报错丢过去。
        problems = [
            f"{'.'.join(str(part) for part in err['loc']) or '参数'}: {err['msg']}"
            for err in exc.errors()
        ]
        return ToolError(
            "INVALID_ARGUMENTS",
            "工具参数不合法 —— " + "；".join(problems) + "。请修正后重试。",
        ).to_payload()

    # --- 4. 注入上下文后执行 ---
    # 注意：ctx 不在 args_model 里，所以永远不会出现在 schema 中，
    # 模型无法构造 tenant_id 来做跨租户访问。
    call_ctx = ctx.with_tool_call(call.id)
    try:
        if registered.needs_ctx:
            data = registered.handler(call_ctx, args)
        else:
            data = registered.handler(args)
    except ToolError as exc:
        # 业务失败：回填给模型，它有机会自我修正。
        return exc.to_payload()

    # 到这里还没 return，说明是未预期的异常（KeyError、数据库挂了……）。
    # 故意不捕获：这是 bug，不是"业务失败"。
    # 让它冒泡到 agent 层统一记日志并返回一个干净的 500，
    # 而不是伪装成 tool error 让模型在同一个坑里重试六次。
    return {"data": data}
