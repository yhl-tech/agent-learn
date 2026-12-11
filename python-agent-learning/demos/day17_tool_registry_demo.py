"""Day 17：将工具描述和函数放在同一条注册记录，按名字调用。"""

from dataclasses import dataclass
from typing import Callable

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day16_tool_responsibilities_demo import tool_agent


@dataclass
class Tool:
    description: str
    run: Callable[[str], dict]


def clarify_page_size(requirement: str) -> dict:
    return {"questions": ["默认每页显示多少条？"] if "分页" in requirement else []}


def main() -> None:
    registry = {
        "extract_components": Tool("拆出页面组件", lambda text: tool_agent.extract_components(text).payload),
        "clarify_page_size": Tool("为分页需求补充待确认的问题", clarify_page_size),
    }
    # 描述和可调用函数来自同一份表；增加新工具不必再同步另一张表。
    requested_name = "clarify_page_size"
    selected = registry[requested_name]
    print_json({
        "available_tools": {name: tool.description for name, tool in registry.items()},
        "requested_tool": requested_name,
        "result": selected.run(ORDER_REQUIREMENT),
    })


if __name__ == "__main__":
    main()
