"""第 6 周：记录本地工具的输入、结果、错误、耗时和 trace_id。"""

import argparse
import importlib
import json
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter
from uuid import uuid4


tool_agent = importlib.import_module("10_requirement_tool_agent")
SAMPLE = "做一个订单列表页，支持搜索、筛选、分页和导出。"
BATCH_CASES = ("normal",) * 4 + ("bad-args",) * 3 + ("empty",) * 2 + ("unknown",)
FAILURE_TYPES = {
    "INVALID_ARGS": "invalid_args",
    "EMPTY_REQUIREMENT": "empty_requirement",
    "UNKNOWN_TOOL": "unknown_tool",
    "TOOL_EXECUTION_FAILED": "tool_execution_error",
}


def sample_calls(case: str) -> list[dict]:
    if case == "normal":
        return [
            {"name": spec.name, "args": {"requirement": SAMPLE}}
            for spec in tool_agent.TOOL_REGISTRY
        ]
    # 保留成功调用作对照；同一次运行因此能看见失败前已完成的步骤。
    calls = {
        "bad-args": {"name": "infer_state", "args": {"requirement": []}},
        "empty": {"name": "infer_state", "args": {"requirement": "  "}},
        "unknown": {"name": "not_registered", "args": {}},
    }
    return [{"name": "extract_components", "args": {"requirement": SAMPLE}}, calls[case]]


def run_traced_calls(calls: list[dict]) -> list[dict]:
    trace_id = str(uuid4())
    events = []
    for step, call in enumerate(calls, start=1):
        start = perf_counter()
        dispatch = tool_agent.run_tool_call(call)
        elapsed_ms = (perf_counter() - start) * 1000

        # 参数错误在调度层；空需求在工具层。先展开两层才能统一统计错误。
        result = dispatch.result
        code = dispatch.error_code or (result.error_code if result else None)
        message = dispatch.error_message or (result.error_message if result else None)
        events.append({
            "trace_id": trace_id,
            "step": step,
            "input": call["args"],
            "output": result.payload if dispatch.success and result else None,
            "tool": dispatch.tool_name,
            "error": None if dispatch.success else {"code": code, "message": message},
            "failure_type": None if dispatch.success else FAILURE_TYPES.get(code, "tool_error"),
            "duration_ms": round(elapsed_ms, 3),
        })
        if not dispatch.success:
            break

    return events


def to_jsonl(events: list[dict]) -> str:
    return "".join(json.dumps(event, ensure_ascii=False) + "\n" for event in events)


def append_jsonl(path: Path, jsonl: str) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(jsonl)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default="normal", choices=["normal", "bad-args", "empty", "unknown", "batch"])
    parser.add_argument("--trace-file", type=Path, help="追加 JSONL 到指定文件；父目录需已存在")
    args = parser.parse_args()

    cases = BATCH_CASES if args.case == "batch" else (args.case,)
    events = [event for case in cases for event in run_traced_calls(sample_calls(case))]
    jsonl = to_jsonl(events)
    sys.stdout.write(jsonl)
    if args.trace_file:
        append_jsonl(args.trace_file, jsonl)

    counts = Counter(event["failure_type"] for event in events if event["failure_type"])
    print(f"{len(cases)} 次运行，{len(events)} 条步骤记录，失败统计：{dict(counts.most_common())}", file=sys.stderr)


if __name__ == "__main__":
    main()
