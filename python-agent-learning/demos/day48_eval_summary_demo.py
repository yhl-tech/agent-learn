"""Day 48：区分失败用例数与可重叠的失败类型计数。"""

from demos._course import print_json
from demos.day43_requirement_eval_demo import load_cases, run_eval


def main() -> None:
    report = run_eval(load_cases())
    print_json({
        "passed": report["passed"],
        "total": report["total"],
        "pass_percent": round(100 * report["pass_rate"], 1),
        "failed_cases": len(report["failures"]),
        "failure_type_hits": sum(report["failures_by_type"].values()),
        "failure_types": report["failures_by_type"],
    })


if __name__ == "__main__":
    main()
