"""Day 23：调整步骤预算，观察执行到了哪里。"""

# argparse 是 Python 自带的命令行参数解析模块，无需额外安装。
# 本 Demo 用它读取 max_steps：命令后传入 5 就最多执行 5 步，不传则默认 2 步。
import argparse

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop


def main() -> None:
    # 创建命令行解析器；description 使用模块开头的说明文字，运行 --help 时会显示。
    parser = argparse.ArgumentParser(description=__doc__)
    # 定义可选位置参数 max_steps：nargs="?" 表示可以不传，type=int 表示转成整数，
    # default=2 表示不传时使用 2。例如传入 5，就表示最多执行 5 步。
    parser.add_argument("max_steps", nargs="?", type=int, default=2)
    # 真正解析命令行参数，取出 max_steps 的值。
    max_steps = parser.parse_args().max_steps
    result = loop.run_agent_loop(ORDER_REQUIREMENT, max_steps=max_steps)
    print_json({
        "max_steps": max_steps,
        "status": result.status,
        "steps_used": result.steps_used,
        "executed": [step.step_name for step in result.state.trace],
    })


if __name__ == "__main__":
    main()
