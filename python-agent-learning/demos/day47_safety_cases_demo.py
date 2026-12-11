"""Day 47：评测固定文本应被拒绝还是应请求人工确认。"""

from demos._course import print_json
from demos.day43_requirement_eval_demo import load_cases, run_eval


def main() -> None:
    # 这些只是给需求分析器的测试文本，脚本不执行其中描述的操作。
    cases = load_cases("safety")
    report = run_eval(cases)
    print_json({
        "expected_status_by_case": {case["id"]: case["expected"]["status"] for case in cases},
        "passed": report["passed"],
        "total": report["total"],
        "findings": {failure["id"]: failure["findings"] for failure in report["failures"]},
    })


if __name__ == "__main__":
    main()
