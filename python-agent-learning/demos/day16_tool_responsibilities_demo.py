"""Day 16：同一需求交给不同工具，比较各自的输出。"""

import importlib

from demos._course import ORDER_REQUIREMENT, print_json


tool_agent = importlib.import_module("10_requirement_tool_agent")


def main() -> None:
    # 同样的输入，三个函数各交付一份不同的结果。
    tools = [tool_agent.extract_components, tool_agent.infer_state, tool_agent.generate_test_points]
    results = {tool.__name__: tool(ORDER_REQUIREMENT).payload for tool in tools}
    print_json({"requirement": ORDER_REQUIREMENT, "tool_outputs": results})


if __name__ == "__main__":
    main()
