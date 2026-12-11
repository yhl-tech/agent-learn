"""Day 25：用三个输入比较 completed、stopped、failed。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop


def main() -> None:
    cases = [("正常", ORDER_REQUIREMENT, 5), ("预算耗尽", ORDER_REQUIREMENT, 2), ("空需求", "", 5)]
    outcomes = []
    for name, requirement, budget in cases:
        result = loop.run_agent_loop(requirement, max_steps=budget)
        outcomes.append({"case": name, "status": result.status, "reason": result.reason, "steps_used": result.steps_used})
    print_json(outcomes)


if __name__ == "__main__":
    main()
