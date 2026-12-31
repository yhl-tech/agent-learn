"""Day 18：对比入参类型错误和业务规则错误。"""

from demos._course import ORDER_REQUIREMENT, print_json
# tool_agent 是 Day 16 中的变量，通过 importlib.import_module() 保存已加载的模块对象。
# 该模块对应项目根目录的 10_requirement_tool_agent.py，里面定义了工具和调度函数。
# 可以把模块理解为“工具箱”：tool_agent.函数名 取出函数，加上括号和参数才执行它。
from demos.day16_tool_responsibilities_demo import tool_agent


def main() -> None:
    reports = []
    for label, requirement in (("正常文本", ORDER_REQUIREMENT), ("误传整数", 18), ("空白字符串", "  ")):
        # 从 tool_agent 模块取出 run_tool_call 函数，再传入工具名和参数进行调用。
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
