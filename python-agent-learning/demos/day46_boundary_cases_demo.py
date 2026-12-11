"""Day 46：区分空需求失败、待澄清和错误地完成。"""

from demos._course import print_json
from demos.day43_requirement_eval_demo import load_cases, loop


def main() -> None:
    rows = []
    for case in load_cases("boundary"):
        run = loop.run_agent_loop(case["input"])
        rows.append({
            "id": case["id"],
            "requirement": case["input"],
            "expected_status": case["expected"]["status"],
            "actual_status": run.status,
            "generated_components": run.state.core_components,
        })
    print_json(rows)


if __name__ == "__main__":
    main()
