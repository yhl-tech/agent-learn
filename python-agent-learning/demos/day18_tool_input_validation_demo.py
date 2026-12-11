"""Day 18：对比入参类型错误和业务规则错误。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day16_tool_responsibilities_demo import tool_agent


def main() -> None:
    reports = []
    for label, requirement in (("正常文本", ORDER_REQUIREMENT), ("误传整数", 18), ("空白字符串", "  ")):
        result = tool_agent.run_tool_call({"name": "infer_state", "args": {"requirement": requirement}})
        # 如果 result.result 有值，说明 schema 通过，已经进入了工具函数。
        reports.append({
            "case": label,
            "schema_passed": result.result is not None,
            "dispatch_error": result.error_code,
            "tool_error": result.result.error_code if result.result else None,
            "success": result.success,
        })
    print_json(reports)


if __name__ == "__main__":
    main()
