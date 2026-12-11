"""Day 40：从每条失败事件提取分类和证据。"""

from demos._course import print_json
from demos.day36_jsonl_trace_demo import run_traced_calls, sample_calls


def main() -> None:
    failures = [run_traced_calls(sample_calls(case))[-1] for case in ("bad-args", "empty", "unknown")]
    print_json([
        {
            "tool": event["tool"], "input": event["input"],
            "error_code": event["error"]["code"], "failure_type": event["failure_type"],
        }
        for event in failures
    ])


if __name__ == "__main__":
    main()
