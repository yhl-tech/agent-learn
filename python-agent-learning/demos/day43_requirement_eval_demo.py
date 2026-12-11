"""第 7 周：评测五步需求分析 Loop；默认展示基线，--strict 让失败返回退出码 1。"""

import argparse
import importlib
import json
from collections import Counter
from pathlib import Path


loop = importlib.import_module("09_requirement_agent_loop")
CASES_PATH = Path(__file__).resolve().parents[1] / "data" / "requirement_eval_cases.json"


def grade_fields(case: dict, result: dict) -> dict:
    expected = case["expected"]
    state = result.get("state", {})
    findings = {}
    if result["status"] != expected["status"]:
        findings["status_mismatch"] = [f"预期 {expected['status']}，实际 {result['status']}"]

    # 组件和状态用精确值匹配；测试点是句子，按关键短语匹配。
    def contains(field: str, term: str) -> bool:
        values = state.get(field, [])
        return any(term in value for value in values) if field == "test_points" else term in values

    for category, fields, should_exist in [
        ("missing_required", expected.get("fields", {}), True),
        ("contains_forbidden", case["forbidden"], False),
    ]:
        mismatches = [
            f"{field}: {term}"
            for field, terms in fields.items()
            for term in terms
            if contains(field, term) != should_exist
        ]
        if mismatches:
            findings[category] = mismatches
    return findings


GRADERS = {"field_rules": grade_fields}


def load_cases(group: str | None = None) -> list[dict]:
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    return [case for case in cases if group is None or case["group"] == group]


def run_eval(cases: list[dict]) -> dict:
    failures = []
    group_counts = {}
    for case in cases:
        group = group_counts.setdefault(case["group"], {"passed": 0, "total": 0})
        group["total"] += 1
        serialized = loop.run_agent_loop(case["input"]).model_dump_json()
        try:
            result = json.loads(serialized)
        except json.JSONDecodeError as error:
            findings = {"invalid_json": [str(error)]}
        else:
            findings = GRADERS[case["grader"]](case, result)
        if findings:
            failures.append({
                "id": case["id"], "group": case["group"], "input": case["input"], "findings": findings,
            })
        else:
            group["passed"] += 1

    passed = len(cases) - len(failures)
    return {
        "passed": passed,
        "total": len(cases),
        "pass_rate": round(passed / len(cases), 3) if cases else None,
        "groups": group_counts,
        # 一条样例可能有多个失败类型，所以此处的计数相加可以大于失败样例数。
        "failures_by_type": dict(Counter(kind for failure in failures for kind in failure["findings"])),
        "failures": failures,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=["normal", "boundary", "safety"], help="只运行指定类别")
    parser.add_argument("--strict", action="store_true", help="任一用例失败时返回退出码 1")
    args = parser.parse_args()

    report = run_eval(load_cases(args.group))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.strict and report["failures"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
