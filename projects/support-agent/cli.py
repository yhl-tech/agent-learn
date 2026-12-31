"""命令行入口：不启动 HTTP 服务，直接在终端里和 Agent 对话。

适合学习和调试，因为你可以在 --verbose 下直接看到：
    模型请求了哪个工具、传了什么参数、花了多久、返回成功还是错误码。

用法：
    .venv/bin/python cli.py                       # 进入多轮对话
    .venv/bin/python cli.py "我的订单到哪了"        # 单轮提问
    .venv/bin/python cli.py --user u_2002 --verbose # 换个用户，验证越权拦截
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from typing import Any

from app import store
from app.agent import SupportAgent
from app.config import Settings
from app.context import RunContext, new_id, new_trace_id
from app.errors import AgentError, ConfigError, ModelError
from app.llm import ChatModel
from app.tools import refund_tools


def _print_trace(trace: list[Any]) -> None:
    for item in trace:
        flag = "OK " if item.ok else f"ERR({item.error_code})"
        print(
            f"  [step {item.step}] {item.tool} {flag} {item.elapsed_ms}ms  args={item.arguments}",
            file=sys.stderr,
        )


async def main() -> int:
    parser = argparse.ArgumentParser(description="轻舟商城售后客服 Agent（命令行版）")
    parser.add_argument("message", nargs="*", help="单轮提问；不填则进入多轮对话")
    parser.add_argument("--tenant", default="t_demo", help="租户 ID，默认 t_demo")
    parser.add_argument("--user", default="u_1001", help="用户 ID，默认 u_1001")
    parser.add_argument("--verbose", action="store_true", help="打印工具调用轨迹")
    args = parser.parse_args()

    if args.verbose:
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")

    # 1) 配置
    try:
        settings = Settings.from_env()
    except ConfigError as exc:
        print(f"配置错误：{exc}", file=sys.stderr)
        return 1

    # 2) 数据层
    store.configure(settings.db_path)
    store.init_db(with_seed=True)

    # 3) 业务策略
    refund_tools.configure(settings.refund_auto_limit_yuan)

    # 4) Agent
    agent = SupportAgent(ChatModel(settings), settings)

    ctx = RunContext(
        tenant_id=args.tenant,
        user_id=args.user,
        conversation_id=new_id("c_"),
        trace_id=new_trace_id(),
    )

    history: list[dict[str, Any]] = []

    async def ask(text: str) -> bool:
        try:
            reply = await agent.run(ctx, text, history=history)
        except (AgentError, ModelError) as exc:
            print(f"本轮失败：{exc}", file=sys.stderr)
            # 失败轮次不写入历史：半截对话会让下一轮更容易出错
            return False
        except Exception as exc:  # 未知异常：打印类型即可，堆栈进日志
            print(f"本轮异常（{type(exc).__name__}），请查看日志。", file=sys.stderr)
            return False

        history[:] = reply.messages
        print(f"助手：{reply.content}")
        if args.verbose:
            _print_trace(reply.trace)
            print(
                f"  usage: prompt={reply.prompt_tokens} completion={reply.completion_tokens}",
                file=sys.stderr,
            )
        return True

    # 单轮模式
    if args.message:
        return 0 if await ask(" ".join(args.message)) else 1

    # 多轮模式
    print(f"已就绪（tenant={args.tenant} user={args.user}）。输入 exit / quit / q 退出。")
    while True:
        try:
            text = input("\n你：").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.lower() in {"exit", "quit", "q"}:
            break
        if not text:
            continue
        await ask(text)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(asyncio.run(main()))
    except KeyboardInterrupt:
        print("\n已退出。", file=sys.stderr)
        sys.exit(130)
