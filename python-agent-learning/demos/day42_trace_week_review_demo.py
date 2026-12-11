"""Day 42：把一次失败的上下两步整理成复盘证据。"""

from demos._course import print_json
from demos.day36_jsonl_trace_demo import run_traced_calls, sample_calls


def main() -> None:
    previous, failed = run_traced_calls(sample_calls("empty"))
    print_json({
        "trace_id": failed["trace_id"],
        "last_successful_tool": previous["tool"],
        "failed_tool": failed["tool"],
        "failed_input": failed["input"],
        "root_cause": failed["error"]["message"],
        "recommendation": "检查第二步参数是在哪里组装的；传入有效需求再重跑。",
    })


if __name__ == "__main__":
    main()
