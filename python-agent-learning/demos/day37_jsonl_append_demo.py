"""Day 37：在临时文件中追加两次 Trace，再逐行读取。"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from demos._course import print_json
from demos.day36_jsonl_trace_demo import append_jsonl, run_traced_calls, sample_calls, to_jsonl


def main() -> None:
    with TemporaryDirectory() as directory:
        path = Path(directory) / "trace.jsonl"
        for case in ("normal", "bad-args"):
            append_jsonl(path, to_jsonl(run_traced_calls(sample_calls(case))))
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    print_json({
        "line_count": len(events),
        "run_count": len({event["trace_id"] for event in events}),
        "last_error": events[-1]["error"]["code"],
    })


if __name__ == "__main__":
    main()
