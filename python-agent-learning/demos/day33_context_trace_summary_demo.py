"""Day 33：用一句相关错误摘要取代完整历史事件。"""

import json

from demos._course import print_json
from demos.day29_context_engineering_demo import build_context


def main() -> None:
    raw_trace = [
        {"step": "解析需求", "output": "订单列表，支持订单号搜索和分页"},
        {"step": "生成输出", "output": "给出了默认每页 20 条"},
        {"step": "检查事实", "error": "需求没有提供默认每页条数"},
    ]
    summary = build_context(use_examples=False, use_recent_trace=True)["recent_trace"]
    print_json({
        "raw_event_count": len(raw_trace),
        "raw_chars": len(json.dumps(raw_trace, ensure_ascii=False)),
        "recent_trace": summary,
        "summary_chars": len(summary),
    })


if __name__ == "__main__":
    main()
