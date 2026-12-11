"""Day 34：固定任务与规则，用离线样例演示如何记录 A/B 结果。"""

from demos._course import print_json
from demos.day29_context_engineering_demo import build_context, run_case


def main() -> None:
    rows = []
    for use_examples in (False, True):
        context = build_context(use_examples=use_examples, use_recent_trace=False)
        result = run_case(context)
        rows.append({
            "example_count": len(context["examples"]),
            "filled_fields": f"{result['populated_fields']}/4",
            "missing_fields": result["missing_fields"],
            "test_points": result["output"]["test_points"],
        })
    print_json({"mode": "fixture", "comparison": rows})


if __name__ == "__main__":
    main()
