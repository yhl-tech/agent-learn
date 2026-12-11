"""Day 32：区分参考样例的行为和当前任务自己的字段。"""

from demos._course import print_json
from demos.day29_context_engineering_demo import build_context, run_case


def main() -> None:
    context = build_context(use_examples=True, use_recent_trace=False)
    example = context["examples"][0]["output"]
    current = run_case(context)["output"]
    print_json({
        "mode": "fixture",
        "example": {"components": example["components"], "questions": example["questions"]},
        "current": {"components": current["components"], "questions": current["questions"]},
        "shared_component_names": sorted(set(example["components"]) & set(current["components"])),
    })


if __name__ == "__main__":
    main()
