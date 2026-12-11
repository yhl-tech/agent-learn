"""Day 35：核对样例对照里只改了一个输入变量。"""

from demos._course import print_json
from demos.day29_context_engineering_demo import build_context


def main() -> None:
    baseline = build_context(use_examples=False, use_recent_trace=True)
    candidate = build_context(use_examples=True, use_recent_trace=True)
    changed = [layer for layer in baseline if baseline[layer] != candidate[layer]]
    print_json({
        "changed_layers": changed,
        "fixed_layers": [layer for layer in baseline if layer not in changed],
        "review": "真实模型实验还要检查测试点是否准确，以及未知页大小有没有被编造。",
    })


if __name__ == "__main__":
    main()
