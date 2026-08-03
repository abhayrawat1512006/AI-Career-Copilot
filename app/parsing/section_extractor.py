import re
import json
import logging
from typing import Dict, Any, List
from app.parsing.schemas import Resume, JobDescription, ExperienceItem, EducationItem, ProjectItem

logger = logging.getLogger(__name__)

# Common skill keywords lexicon for fast rule-based extraction fallback
SKILL_LEXICON = [
    "Python", "JavaScript", "TypeScript", "React", "Node.js", "FastAPI", "Docker", "Kubernetes",
    "SQL", "PostgreSQL", "MongoDB", "AWS", "GCP", "Azure", "Git", "CI/CD", "REST API", "GraphQL",
    "Machine Learning", "Deep Learning", "PyTorch", "TensorFlow", "Pandas", "NumPy", "Scikit-Learn",
    "RAG", "LLM", "LangChain", "LlamaIndex", "Vector DB", "ChromaDB", "Pinecone", "TailwindCSS",
    "HTML", "CSS", "C++", "Java", "Go", "Rust", "System Design", "Microservices", "Agile", "Scrum"
]

def parse_resume_heuristics(text: str) -> Resume:
    """Fast rule/regex heuristic parser for Resume text."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    
    # Extract Email & Phone
    email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    phone_match = re.search(r'\(?\+?\d{1,3}\)?[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', text)
    
    email = email_match.group(0) if email_match else None
    phone = phone_match.group(0) if phone_match else None
    
    # Extract Candidate Name (first non-empty line usually)
    candidate_name = lines[0] if lines else "Candidate"
    if len(candidate_name.split()) > 4 or "@" in candidate_name or "Resume" in candidate_name:
        candidate_name = "Candidate"

    # Extract Skills
    found_skills = []
    text_lower = text.lower()
    for skill in SKILL_LEXICON:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            
    # Naive Section Splitting
    summary = ""
    experience_list: List[ExperienceItem] = []
    education_list: List[EducationItem] = []
    projects_list: List[ProjectItem] = []
    
    current_section = "summary"
    section_texts = {"summary": [], "experience": [], "education": [], "projects": []}
    
    for line in lines:
        l_lower = line.lower()
        if any(kw in l_lower for kw in ["experience", "employment", "work history"]):
            current_section = "experience"
            continue
        elif any(kw in l_lower for kw in ["education", "academic"]):
            current_section = "education"
            continue
        elif any(kw in l_lower for kw in ["projects", "personal projects"]):
            current_section = "projects"
            continue
        elif any(kw in l_lower for kw in ["skills", "technical skills"]):
            current_section = "skills"
            continue

        if current_section in section_texts:
            section_texts[current_section].append(line)

    summary = " ".join(section_texts["summary"][:5]) if section_texts["summary"] else "Professional background overview."
    
    if section_texts["experience"]:
        exp_text = " ".join(section_texts["experience"])
        experience_list.append(ExperienceItem(
            title="Software / Tech Professional",
            company="Previous Organization",
            duration="Recent",
            description=exp_text[:400],
            technologies=[s for s in found_skills[:5]]
        ))
        
    if section_texts["education"]:
        edu_text = " ".join(section_texts["education"])
        education_list.append(EducationItem(
            degree="Bachelor / Master Degree",
            institution="University",
            year="2020",
            details=edu_text[:200]
        ))
        
    if section_texts["projects"]:
        proj_text = " ".join(section_texts["projects"])
        projects_list.append(ProjectItem(
            name="Key Career Project",
            description=proj_text[:300],
            technologies=[s for s in found_skills[2:6]]
        ))

    return Resume(
        raw_text=text,
        candidate_name=candidate_name,
        email=email,
        phone=phone,
        summary=summary,
        skills=found_skills,
        experience=experience_list,
        education=education_list,
        projects=projects_list
    )


def parse_jd_heuristics(text: str, title: str = "Target Position") -> JobDescription:
    """Fast rule/regex heuristic parser for Job Description text."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    
    # Extract Title if in text
    first_line = lines[0] if lines else title
    if len(first_line) < 60 and not title or title == "Target Position":
        title = first_line

    text_lower = text.lower()
    found_skills = []
    for skill in SKILL_LEXICON:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            
    responsibilities = []
    for line in lines:
        if line.startswith("-") or line.startswith("•") or line.startswith("*"):
            clean_l = re.sub(r'^[-•*\s]+', '', line)
            if len(clean_l) > 10:
                responsibilities.append(clean_l)
                
    if not responsibilities:
        responsibilities = [line for line in lines if len(line) > 30][:5]

    company = "Hiring Organization"
    comp_match = re.search(r'(?:Company|Target Company):\s*([^\n]+)', text, re.IGNORECASE)
    if comp_match:
        company = comp_match.group(1).strip()

    return JobDescription(
        raw_text=text,
        title=title,
        company=company,
        required_skills=found_skills[:8],
        preferred_skills=found_skills[8:12],
        experience_required="3+ years",
        responsibilities=responsibilities[:6]
    )
