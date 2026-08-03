import sys
import os
import time
import json
import logging
from typing import Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from evals.week1_eval import run_week1_eval
from evals.week2_eval import run_week2_eval
from evals.week3_eval import run_week3_eval

logger = logging.getLogger(__name__)

def run_full_eval_suite() -> Dict[str, Any]:
    logger.info("=========================================================")
    logger.info("   AI CAREER COPILOT - FULL AUTOMATED EVALUATION SUITE   ")
    logger.info("=========================================================")

    start_time = time.time()

    w1 = run_week1_eval()
    w2 = run_week2_eval()
    w3 = run_week3_eval()

    total_cases = w1["total_cases"] + w2["total_cases"] + w3["total_cases"]
    total_passed = w1["passed_cases"] + w2["passed_cases"] + w3["passed_cases"]
    overall_accuracy = (total_passed / max(total_cases, 1)) * 100.0
    elapsed = round((time.time() - start_time) * 1000, 2)

    report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "benchmark_summary": {
            "total_eval_cases": total_cases,
            "total_passed_cases": total_passed,
            "overall_accuracy_pct": round(overall_accuracy, 1),
            "total_latency_ms": elapsed,
            "avg_latency_per_case_ms": round(elapsed / max(total_cases, 1), 2),
            "estimated_provider_cost_usd": 0.0004
        },
        "weekly_breakdown": [w1, w2, w3]
    }

    report_path = os.path.join(os.path.dirname(__file__), "eval_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    logger.info(f"Full evaluation report generated at: {report_path}")
    logger.info(f"Overall Accuracy: {report['benchmark_summary']['overall_accuracy_pct']}% across {total_cases} test cases.")
    return report

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    res = run_full_eval_suite()
    print(json.dumps(res, indent=2))
