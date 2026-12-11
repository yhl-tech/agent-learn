"""Day 19：复现三种错误，按错误码选择不同的处理。"""

from demos._course import print_json
from demos.day16_tool_responsibilities_demo import tool_agent


def main() -> None:
    actions = {
        "UNKNOWN_TOOL": "从注册表重新选择工具",
        "INVALID_ARGS": "按参数 schema 补齐字段或修正类型",
        "EMPTY_REQUIREMENT": "向用户追问页面需求",
    }
    reports = []
    for call in tool_agent.FAILURE_TOOL_CALLS:
        dispatch = tool_agent.run_tool_call(call)
        # 空需求由工具返回，其余两类在调度层就被拒绝。
        code = dispatch.error_code or (dispatch.result.error_code if dispatch.result else None)
        reports.append({"tool": call["name"], "error_code": code, "next_action": actions.get(code)})
    print_json(reports)


if __name__ == "__main__":
    main()
