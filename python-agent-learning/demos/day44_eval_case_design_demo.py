"""Day 44：从输入、期望、禁止项和 grader 看一条 Eval 怎么判分。"""

from copy import deepcopy

from demos._course import print_json
from demos.day43_requirement_eval_demo import GRADERS, load_cases, loop


def main() -> None:
    case = next(case for case in load_cases("normal") if case["id"] == "normal-order-list")
    grader = GRADERS[case["grader"]]
    good = loop.run_agent_loop(case["input"]).model_dump()
    bad = deepcopy(good)
    # 模拟多生成了一项：必需字段都满足，仍应被 forbidden 拦住。
    bad["state"]["core_components"].append("BatchActionBar")
    print_json({
        "case": case,
        "actual_findings": grader(case, good),
        "after_adding_unrequested_component": grader(case, bad),
    })


if __name__ == "__main__":
    main()
