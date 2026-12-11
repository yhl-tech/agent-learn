"""Day 21：同一个工具调用请求，从字典到实际执行。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day16_tool_responsibilities_demo import tool_agent


def main() -> None:
    call = {"name": "extract_components", "args": {"requirement": ORDER_REQUIREMENT}}
    state = tool_agent.RequirementToolAgentState(requirement=ORDER_REQUIREMENT)
    before = list(state.core_components)

    # 手上只有调用字典时，State 没有改变；调度后才拿得到函数的返回值。
    dispatch = tool_agent.run_tool_call(call)
    after_dispatch = list(state.core_components)
    if dispatch.success and dispatch.result:
        # 更新 Agent 的工作记忆又是独立一步。
        state.core_components = dispatch.result.payload["components"]

    print_json({
        "request": call,
        "before_dispatch": before,
        "after_dispatch": after_dispatch,
        "after_state_update": state.core_components,
    })


if __name__ == "__main__":
    main()
