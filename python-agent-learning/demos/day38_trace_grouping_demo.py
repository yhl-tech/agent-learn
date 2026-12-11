"""Day 38：把同一次运行的事件通过 trace_id 汇总。"""

from collections import defaultdict

from demos._course import print_json
from demos.day36_jsonl_trace_demo import run_traced_calls, sample_calls


def main() -> None:
    grouped = defaultdict(list)
    # 同样的请求跑两次，也必须有两组独立的 trace_id。
    for _ in range(2):
        for event in run_traced_calls(sample_calls("normal")):
            grouped[event["trace_id"]].append({"step": event["step"], "tool": event["tool"]})
    print_json(dict(grouped))


if __name__ == "__main__":
    main()
