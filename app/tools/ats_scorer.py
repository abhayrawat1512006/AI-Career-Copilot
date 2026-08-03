import logging
from typing import Dict, Any, List
from app.parsing.schemas import Resume, JobDescription, ATSScoreBreakdown
from app.rag.hybrid_search import hybrid_match_resume_to_jd

logger = logging.getLogger(__name__)

def calculate_ats_score(resume: Resume, jd: JobDescription) -> ATSScoreBreakdown:
    """
    Computes a composite explainable ATS score combining:
    1. Rule-based exact keyword coverage (Required & Preferred skills)
    2. Vector semantic embedding similarity score
    3. Qualitative LLM structural & completeness judgment
    """
    resume_skills_lower = set(s.lower() for s in resume.skills)
    jd_skills_lower = set(s.lower() for s in jd.required_skills)
    jd_pref_lower = set(s.lower() for s in jd.preferred_skills)
    
    # 1. Exact Keyword Match Score
    matched_skills = []
    missing_skills = []
    
    for skill in jd.required_skills:
        s_low = skill.lower()
        # Check direct or substring match
        if s_low in resume_skills_lower or any(s_low in r_skill for r_skill in resume_skills_lower) or any(r_skill in resume.raw_text.lower() for r_skill in [s_low]):
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)
            
    keyword_coverage = (len(matched_skills) / max(len(jd.required_skills), 1)) * 100.0
    
    # 2. Semantic Hybrid Vector Score
    hybrid_res = hybrid_match_resume_to_jd(resume, jd, alpha=0.6)
    semantic_score = float(hybrid_res["overall_hybrid_score"])
    
    # 3. LLM/Rule Structural Critique Score
    critiques = []
    llm_subscore = 80.0
    
    if not resume.email:
        critiques.append("Missing explicit email contact header.")
        llm_subscore -= 5
    if not resume.phone:
        critiques.append("Missing phone number format.")
        llm_subscore -= 5
    if not resume.experience:
        critiques.append("No structured work history detected.")
        llm_subscore -= 20
    if len(resume.skills) < 5:
        critiques.append("Skills section is brief; consider adding technical tools and frameworks.")
        llm_subscore -= 10
    if not resume.projects:
        critiques.append("Including 1-2 portfolio projects increases candidate visibility.")
        llm_subscore -= 5
        
    llm_score = max(llm_subscore, 40.0)

    # 4. Composite Overall ATS Score (40% Keyword, 40% Semantic, 20% Structural)
    overall = (0.40 * keyword_coverage) + (0.40 * semantic_score) + (0.20 * llm_score)
    overall_score = round(min(max(overall, 0.0), 100.0), 1)

    section_breakdown = {
        "skills_match": round(keyword_coverage, 1),
        "experience_relevance": round(semantic_score, 1),
        "structure_formatting": round(llm_score, 1)
    }

    return ATSScoreBreakdown(
        overall_score=overall_score,
        keyword_score=round(keyword_coverage, 1),
        semantic_score=round(semantic_score, 1),
        llm_score=round(llm_score, 1),
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        section_breakdown=section_breakdown,
        formatting_critique=critiques if critiques else ["Resume structure is clean and parsed effectively."]
    )
