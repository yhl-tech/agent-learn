"""Day 52：把实际 Eval 结果输出为一份 Markdown 基线表。"""

from demos.day43_requirement_eval_demo import load_cases, run_eval


def main() -> None:
    report = run_eval(load_cases())
    print("## 页面需求 Loop 评测基线\n")
    print("| 分组 | 通过 | 总数 |\n| --- | ---: | ---: |")
    for group, counts in report["groups"].items():
        print(f"| {group} | {counts['passed']} | {counts['total']} |")
    print(f"| 合计 | {report['passed']} | {report['total']} |")
    print("\n至少有一次命中的失败类型：")
    for kind, count in report["failures_by_type"].items():
        print(f"- {kind}: {count}")


if __name__ == "__main__":
    main()
