"""Day 30：给新页面填同一份五层上下文模板。"""

from demos._course import print_json
from demos.day29_context_engineering_demo import build_context


def main() -> None:
    context = build_context(use_examples=False, use_recent_trace=False)
    context["task"] = "设计审批详情页，展示当前审批进度。哪些角色可以查看尚未说明。"
    # 保留稳定规则和 schema，针对本轮填写 task，按需补充样例和失败摘要。
    print_json({
        "fixed_layers": ["system", "schema"],
        "per_request_layers": ["task", "examples", "recent_trace"],
        "context": context,
    })


if __name__ == "__main__":
    main()
