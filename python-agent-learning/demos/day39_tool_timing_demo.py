"""Day 39：按本次实测耗时为步骤排序。"""

from demos._course import print_json
from demos.day36_jsonl_trace_demo import run_traced_calls, sample_calls


def main() -> None:
    events = run_traced_calls(sample_calls("normal"))
    longest_first = sorted(events, key=lambda event: event["duration_ms"], reverse=True)
    print_json([
        {"step": event["step"], "tool": event["tool"], "duration_ms": event["duration_ms"]}
        for event in longest_first
    ])


if __name__ == "__main__":
    main()
