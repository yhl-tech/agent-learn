"""Day 28：从实际 Trace 生成流程图文字和终止条件对照。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop, run_risk_scenario


def main() -> None:
    full = loop.run_agent_loop(ORDER_REQUIREMENT)
    limited = loop.run_agent_loop(ORDER_REQUIREMENT, max_steps=2)
    failed = run_risk_scenario("failed")
    print_json({
        "steps": " → ".join(step.act for step in full.state.trace),
        "stop_conditions": [
            {"when": "所有步骤完成", "status": full.status},
            {"when": "达到执行预算", "status": limited.status},
            {"when": "风险步骤发生不可重试错误", "status": failed["status"]},
        ],
        "review": "预算和单步重试次数分别约束什么？",
    })


if __name__ == "__main__":
    main()
