"""Day 27：用同一个 Loop 跑五条需求，缩成便于人工检查的对照表。"""

from demos._course import print_json
from demos.day22_agent_loop_demo import loop


def main() -> None:
    rows = []
    for requirement in loop.SAMPLE_REQUIREMENTS:
        result = loop.run_agent_loop(requirement)
        rows.append({
            "requirement": requirement,
            "status": result.status,
            "components": result.state.core_components,
            "test_points": result.state.test_points,
        })
    print_json(rows)


if __name__ == "__main__":
    main()
