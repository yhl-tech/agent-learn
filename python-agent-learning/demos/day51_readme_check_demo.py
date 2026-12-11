"""Day 51：模拟新读者，核对 README 指向的上手入口。"""

from pathlib import Path

from demos._course import print_json


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    readme = (root / "README.md").read_text(encoding="utf-8")
    routes = {
        "依赖": "requirements.txt",
        "五步 Loop": "09_requirement_agent_loop.py",
        "Trace": "demos/day36_jsonl_trace_demo.py",
        "Eval": "demos/day43_requirement_eval_demo.py",
        "按天学习": "docs/roadmaps/agent_development_daily_course_day16_56.md",
    }
    print_json([
        {
            "entry": label,
            "path": path,
            "documented_in_readme": path in readme,
            "file_exists": (root / path).is_file(),
        }
        for label, path in routes.items()
    ])


if __name__ == "__main__":
    main()
