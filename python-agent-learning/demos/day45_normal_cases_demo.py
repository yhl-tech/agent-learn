"""Day 45：把正常需求按页面逐条对照成功条件和实际失败。"""

from demos._course import print_json
from demos.day43_requirement_eval_demo import load_cases, run_eval


def main() -> None:
    cases = load_cases("normal")
    report = run_eval(cases)
    failures = {failure["id"]: failure["findings"] for failure in report["failures"]}
    print_json([
        {
            "id": case["id"],
            "requirement": case["input"],
            "required_components": case["expected"]["fields"]["core_components"],
            "passed": case["id"] not in failures,
            "findings": failures.get(case["id"], {}),
        }
        for case in cases
    ])


if __name__ == "__main__":
    main()
