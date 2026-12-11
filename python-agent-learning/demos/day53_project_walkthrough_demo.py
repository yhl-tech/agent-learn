"""Day 53：一次演示完成、预算停止、工具错误和离线评测。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop
from demos.day36_jsonl_trace_demo import run_traced_calls, sample_calls
from demos.day43_requirement_eval_demo import load_cases, run_eval


def main() -> None:
    completed = loop.run_agent_loop(ORDER_REQUIREMENT)
    stopped = loop.run_agent_loop(ORDER_REQUIREMENT, max_steps=2)
    failed_tool = run_traced_calls(sample_calls("bad-args"))[-1]
    report = run_eval(load_cases())
    print_json({
        "normal_loop": {"status": completed.status, "components": completed.state.core_components},
        "limited_loop": {"status": stopped.status, "reason": stopped.reason},
        "failed_tool": {key: failed_tool[key] for key in ("trace_id", "tool", "error")},
        "eval": {"passed": report["passed"], "total": report["total"]},
    })


if __name__ == "__main__":
    main()
