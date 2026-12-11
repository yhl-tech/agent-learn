"""Day 24：风险步骤失败时，从 State 恢复已经完成的几步。"""

from demos._course import print_json
from demos.day22_agent_loop_demo import run_risk_scenario


def main() -> None:
    result = run_risk_scenario("failed")
    state = result["state"]
    print_json({
        "status": result["status"],
        "completed_steps": [step["step_name"] for step in state["trace"] if step["error"] is None],
        "failed_step": state["trace"][-1]["step_name"],
        "retained_components": state["core_components"],
        "retained_states": state["state_requirements"],
        "unfinished_test_points": state["test_points"],
    })


if __name__ == "__main__":
    main()
