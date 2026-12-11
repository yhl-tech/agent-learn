"""Day 50：从一个命令行入口把实际需求传给五步 Loop。"""

import argparse

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("requirement", nargs="?", default=ORDER_REQUIREMENT, help="一句页面需求")
    result = loop.run_agent_loop(parser.parse_args().requirement)
    state = result.state
    print_json({
        "requirement": state.requirement,
        "status": result.status,
        "reason": result.reason,
        "page_goal": state.page_goal,
        "components": state.core_components,
        "states": state.state_requirements,
        "risks": state.risk_points,
        "test_points": state.test_points,
    })


if __name__ == "__main__":
    main()
