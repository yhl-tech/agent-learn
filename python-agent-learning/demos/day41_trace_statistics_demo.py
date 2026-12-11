"""Day 41：按运行统计失败，区分运行数和步骤事件数。"""

from collections import Counter

from demos._course import print_json
from demos.day36_jsonl_trace_demo import BATCH_CASES, run_traced_calls, sample_calls


def main() -> None:
    runs = [run_traced_calls(sample_calls(case)) for case in BATCH_CASES]
    # 当前流程在首次失败时停止，所以每次运行只检查最后一步。
    failures = Counter(run[-1]["failure_type"] for run in runs if run[-1]["error"])
    print_json({
        "runs": len(runs),
        "events": sum(map(len, runs)),
        "failed_runs": sum(failures.values()),
        "failure_type_counts": dict(failures.most_common()),
    })


if __name__ == "__main__":
    main()
