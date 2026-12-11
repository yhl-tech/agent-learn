"""Day 54：用实际运行数据解释各模块的输入、输出和边界。"""

from demos._course import ORDER_REQUIREMENT, print_json
from demos.day22_agent_loop_demo import loop
from demos.day29_context_engineering_demo import build_context
from demos.day36_jsonl_trace_demo import run_traced_calls, sample_calls
from demos.day43_requirement_eval_demo import load_cases


def main() -> None:
    context = build_context(use_examples=True, use_recent_trace=False)
    state = loop.run_agent_loop(ORDER_REQUIREMENT).state
    tool_event = run_traced_calls(sample_calls("normal"))[0]
    eval_case = load_cases("normal")[0]
    # 有实际接口可对照；这四组练习没有串成一个服务。
    print_json({
        "context_input_layers": list(context),
        "loop_step_order": [step.step_name for step in state.trace],
        "tool_trace_event_fields": list(tool_event),
        "eval_checks": {"required": eval_case["expected"], "forbidden": eval_case["forbidden"]},
    })


if __name__ == "__main__":
    main()
