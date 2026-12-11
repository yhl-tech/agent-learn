"""Day 49：保留同一断言，验证修复弹窗误判后没有破坏抽屉。"""

from copy import deepcopy

from demos._course import print_json
from demos.day43_requirement_eval_demo import grade_fields, load_cases, loop


def candidate_response(requirement: str, baseline: dict) -> dict:
    # 只在本次演示修正明确写了“详情弹窗”的输出，不修改主 Loop。
    candidate = deepcopy(baseline)
    if "详情弹窗" in requirement:
        components = candidate["state"]["core_components"]
        candidate["state"]["core_components"] = [
            "DetailDialog" if name == "DetailDrawer" else name for name in components
        ]
    return candidate


def main() -> None:
    ids = {"normal-detail-dialog", "normal-record-drawer"}
    reports = []
    for case in load_cases("normal"):
        if case["id"] not in ids:
            continue
        requirement = case["input"]
        baseline = loop.run_agent_loop(requirement).model_dump()
        reports.append({
            "id": case["id"],
            "before": grade_fields(case, baseline),
            "after": grade_fields(case, candidate_response(requirement, baseline)),
        })
    print_json(reports)


if __name__ == "__main__":
    main()
