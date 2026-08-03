import sys
import os
import logging
from typing import Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.parsing.section_extractor import parse_resume_heuristics, parse_jd_heuristics
from app.tools.cover_letter import generate_cover_letter
from app.tools.interview_gen import generate_interview_questions
from app.tools.roadmap_gen import generate_roadmap

logger = logging.getLogger(__name__)

def run_week2_eval() -> Dict[str, Any]:
    logger.info("--- Starting Week 2 Evals: Generation Tools & Grounding Quality ---")
    
    resume_text = "Morgan Lee\nSkills: Python, FastAPI, React, Docker, SQL.\nExperience: Software Developer at FinTech Solutions."
    jd_text = "Senior Software Engineer\nCompany: PayTech Inc\nRequired Skills: Python, FastAPI, React, Kubernetes, AWS."

    resume = parse_resume_heuristics(resume_text)
    jd = parse_jd_heuristics(jd_text, title="Senior Software Engineer")

    checks = []

    # 1. Cover Letter Grounding Check
    cl = generate_cover_letter(resume, jd, tone="Formal")
    cl_grounded = "Python" in cl.body and "PayTech" in cl.body and not ("Java" in cl.body)
    checks.append({"tool": "Cover Letter Generator", "test": "Groundedness & Tone", "passed": cl_grounded})

    # 2. Interview Question Diversity Check
    questions = generate_interview_questions(resume, jd, count=5)
    has_tech = any(q.category == "Technical" for q in questions)
    has_behavioral = any(q.category == "Behavioral" for q in questions)
    checks.append({"tool": "Interview Generator", "test": "Question Category Diversity", "passed": (has_tech and has_behavioral)})

    # 3. Learning Roadmap Step Check
    missing_skills = ["Kubernetes", "AWS"]
    rm = generate_roadmap(missing_skills, target_role="Senior Software Engineer")
    rm_valid = len(rm.steps) >= len(missing_skills) and rm.total_estimated_weeks > 0
    checks.append({"tool": "Learning Roadmap Generator", "test": "Coverage & Duration Calculation", "passed": rm_valid})

    passed_cnt = sum(1 for c in checks if c["passed"])
    return {
        "suite": "Week 2 - Generation Tools & Grounding Quality",
        "total_cases": len(checks),
        "passed_cases": passed_cnt,
        "accuracy_pct": round((passed_cnt / len(checks)) * 100.0, 1),
        "cases": checks
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(run_week2_eval())
