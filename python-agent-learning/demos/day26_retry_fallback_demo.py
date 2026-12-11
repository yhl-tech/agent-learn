"""Day 26：区分重试成功、重试耗尽后兜底、不可重试。"""

from demos._course import print_json
from demos.day22_agent_loop_demo import run_risk_scenario


def main() -> None:
    reports = []
    for scenario in ("retry", "fallback", "failed"):
        result = run_risk_scenario(scenario)
        reports.append({
            "scenario": scenario,
            "status": result["status"],
            "risk_attempts": len(result["risk_attempts"]),
            "fallback_used": result["fallback_used"],
            "risk_points": result["state"]["risk_points"],
        })
    print_json(reports)


if __name__ == "__main__":
    main()
