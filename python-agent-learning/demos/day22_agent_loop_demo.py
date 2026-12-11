"""第 4 周：用固定场景观察五步 Loop，运行 python -m demos.day22_agent_loop_demo。"""

import argparse
import importlib
import json
from unittest.mock import patch


# 根目录的练习脚本以数字开头，用 importlib 导入，复用已有的状态和循环。
loop = importlib.import_module("09_requirement_agent_loop")


class TemporaryRiskError(RuntimeError):
    """教学用的临时故障，和不该重试的 ValueError 区分开。"""


def run_risk_scenario(mode: str) -> dict:
    attempts = []
    fallback_used = False
    risk_step = next(step for step in loop.AGENT_STEPS if step.name == "generate_risk_points")

    def try_risk_step(state: loop.RequirementAgentState) -> str:
        attempts.append(f"attempt_{len(attempts) + 1}")
        if mode == "failed":
            raise ValueError("模拟风险输入不合法")
        if len(attempts) == 1 or mode == "fallback":
            raise TemporaryRiskError("模拟风险服务暂不可用")
        return risk_step.handler(state)

    def risk_with_retry(state: loop.RequirementAgentState) -> str:
        nonlocal fallback_used
        # 一次初始调用加一次重试，重试次数与 Loop 的步骤上限分开。
        for _ in range(2):
            try:
                return try_risk_step(state)
            except TemporaryRiskError:
                continue
        # 风险内容可由人补充；这条提示不能当成正常生成的风险结果。
        fallback_used = True
        state.risk_points = ["风险步骤暂不可用，需人工补充风险点"]
        return "fallback：风险分析未完成，保留已有结果"

    replacement = risk_step.model_copy(update={"handler": risk_with_retry})
    steps = [replacement if step is risk_step else step for step in loop.AGENT_STEPS]
    # 只在这次演示中替换风险步骤，原有五步流程和项目脚本无需改动。
    with patch.object(loop, "AGENT_STEPS", steps):
        result = loop.run_agent_loop(loop.SAMPLE_REQUIREMENTS[1])
    return {
        **result.model_dump(),
        "risk_attempts": attempts,
        "fallback_used": fallback_used,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "scenario",
        nargs="?",
        default="completed",
        choices=["completed", "stopped", "failed", "retry", "fallback", "batch"],
    )
    scenario = parser.parse_args().scenario

    if scenario == "batch":
        output = [loop.run_agent_loop(task).model_dump() for task in loop.SAMPLE_REQUIREMENTS]
    elif scenario in {"failed", "retry", "fallback"}:
        output = run_risk_scenario(scenario)
    else:
        max_steps = 2 if scenario == "stopped" else 5
        output = loop.run_agent_loop(loop.SAMPLE_REQUIREMENTS[1], max_steps=max_steps).model_dump()

    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
