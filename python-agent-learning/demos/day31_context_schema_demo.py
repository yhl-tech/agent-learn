"""Day 31：用同一个输出 schema 检查正确值和非法枚举。"""

from pydantic import ValidationError

from demos._course import print_json
from demos.day29_context_engineering_demo import PageAnalysis, build_context, run_case


def main() -> None:
    context = build_context(use_examples=True, use_recent_trace=False)
    payload = run_case(context)["output"]
    report = {"valid_page_type": PageAnalysis.model_validate(payload).page_type}

    # JSON 格式合法也可能违反 schema：desktop 不在页面类型的枚举里。
    try:
        PageAnalysis.model_validate({**payload, "page_type": "desktop"})
    except ValidationError as error:
        report["validation"] = error.errors(include_url=False, include_context=False)
    print_json(report)


if __name__ == "__main__":
    main()
