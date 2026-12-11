"""Day 20：对比完整调用和首步失败时，State 里的工具 Trace。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day16_tool_responsibilities_demo import tool_agent


def main() -> None:
    runs = []
    for requirement in (ORDER_REQUIREMENT, ""):
        run = tool_agent.run_requirement_tool_agent(requirement)
        runs.append({
            "status": run.status,
            "steps_used": run.steps_used,
            "trace": [
                {
                    "tool": event.tool_name,
                    "args": event.tool_args,
                    "result": event.tool_result.payload,
                    "error": event.error,
                }
                for event in run.state.trace
            ],
        })
    print_json(runs)


if __name__ == "__main__":
    main()
