"""Day 23：调整步骤预算，观察执行到了哪里。"""

import argparse

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("max_steps", nargs="?", type=int, default=2)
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
