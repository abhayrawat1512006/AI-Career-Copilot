import sys
import os
import logging
from typing import Dict, Any

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.parsing.section_extractor import parse_resume_heuristics, parse_jd_heuristics
from app.tools.ats_scorer import calculate_ats_score

logger = logging.getLogger(__name__)

SAMPLE_PAIRS = [
    {
        "name": "Pair 1: Perfect Software Engineer Match",
        "resume": "Alex Developer\nSkills: Python, FastAPI, Docker, PostgreSQL, React, TypeScript.\nExperience: 4 years as Full Stack Engineer building REST APIs.",
        "jd": "Senior Full Stack Developer\nRequired Skills: Python, FastAPI, Docker, PostgreSQL, React.\nResponsibilities: Build microservices.",
        "expected_score_min": 75.0
    },
    {
        "name": "Pair 2: Partial Data Analyst Match",
        "resume": "Sam Analyst\nSkills: Python, SQL, Tableau, Excel, Pandas.\nExperience: Data analyst creating dashboards.",
        "jd": "Lead Machine Learning Engineer\nRequired Skills: PyTorch, TensorFlow, C++, Kubernetes, CUDA, Distributed Systems.",
        "expected_score_max": 50.0
    },
    {
        "name": "Pair 3: DevOps & Cloud Match",
        "resume": "Jordan DevOps\nSkills: AWS, Terraform, Docker, Kubernetes, CI/CD, Python, Shell.\nExperience: Cloud infrastructure engineer.",
        "jd": "DevOps Architect\nRequired Skills: AWS, Terraform, Kubernetes, Docker, CI/CD.",
        "expected_score_min": 80.0
    }
]

def run_week1_eval() -> Dict[str, Any]:
    logger.info("--- Starting Week 1 Evals: Resume Parsing & ATS Matching ---")
    results = []
    passed = 0

    for pair in SAMPLE_PAIRS:
        r = parse_resume_heuristics(pair["resume"])
        j = parse_jd_heuristics(pair["jd"])
        ats = calculate_ats_score(r, j)
        
        score = ats.overall_score
        is_pass = True
        
        if "expected_score_min" in pair and score < pair["expected_score_min"]:
            is_pass = False
        if "expected_score_max" in pair and score > pair["expected_score_max"]:
            is_pass = False

        if is_pass:
            passed += 1

        results.append({
            "test_name": pair["name"],
            "overall_score": score,
            "keyword_score": ats.keyword_score,
            "semantic_score": ats.semantic_score,
            "passed": is_pass
        })

    accuracy = (passed / len(SAMPLE_PAIRS)) * 100.0
    return {
        "suite": "Week 1 - Resume Parsing & ATS Matching",
        "total_cases": len(SAMPLE_PAIRS),
        "passed_cases": passed,
        "accuracy_pct": round(accuracy, 1),
        "cases": results
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(run_week1_eval())
