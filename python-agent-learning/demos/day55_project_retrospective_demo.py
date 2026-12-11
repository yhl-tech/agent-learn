"""Day 55：用可复现的成功路径和失败样例写项目复盘。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day43_requirement_eval_demo import load_cases, loop, run_eval


def main() -> None:
    budgeted = loop.run_agent_loop(ORDER_REQUIREMENT, max_steps=2)
    vague = next(case for case in load_cases("boundary") if case["id"] == "boundary-vague")
    report = run_eval([vague])
    print_json({
        "what_worked": {"max_steps": 2, "status": budgeted.status, "steps_used": budgeted.steps_used},
        "what_failed": report["failures"][0] if report["failures"] else None,
        "next_step": "加入澄清分支；以同一条模糊需求重新评测。",
    })


if __name__ == "__main__":
    main()
