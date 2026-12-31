"""Day 16：同一需求交给不同工具，比较各自的输出。"""

import importlib

from demos._course import ORDER_REQUIREMENT, print_json


tool_agent = importlib.import_module("10_requirement_tool_agent")


def main() -> None:
    # 同样的输入，三个函数各交付一份不同的结果。
    tools = [tool_agent.extract_components, tool_agent.infer_state, tool_agent.generate_test_points]
    # 字典推导式把“生成什么”放在前面，把“怎样遍历”放在后面。
    # 阅读时先看 for tool in tools，知道 tool 是每次取出的函数，再看前面的键和值。
    # 键是 tool.__name__（函数名）；值是调用 tool(ORDER_REQUIREMENT) 后取得的 payload。
    # 执行时逐个处理工具，组成字典，全部完成后赋给 results。
    # 先看 for 是阅读技巧，不代表 Python 代码都从右往左执行。
    results = {tool.__name__: tool(ORDER_REQUIREMENT).payload for tool in tools}
    print_json({"requirement": ORDER_REQUIREMENT, "tool_outputs": results})


if __name__ == "__main__":
    main()
