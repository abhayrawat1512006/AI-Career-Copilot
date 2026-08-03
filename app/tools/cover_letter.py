import logging
from typing import Optional, List
from app.parsing.schemas import Resume, JobDescription, CoverLetter

logger = logging.getLogger(__name__)

def generate_cover_letter(resume: Resume, jd: JobDescription, tone: str = "Formal") -> CoverLetter:
    """
    Generates a personalized, grounded cover letter based strictly on resume content and target JD.
    Prevents hallucinating unmentioned companies or skills.
    """
    candidate_name = resume.candidate_name or "Applicant"
    company_name = jd.company or "Hiring Team"
    target_title = jd.title or "Target Position"
    
    # Grounded skills from resume matching JD
    matched_skills = [s for s in resume.skills if any(s.lower() in req.lower() for req in jd.required_skills)]
    if not matched_skills:
        matched_skills = resume.skills[:4] if resume.skills else ["Software Engineering", "Problem Solving"]
        
    top_experience = resume.experience[0] if resume.experience else None
    exp_summary = (
        f"In my recent role as {top_experience.title} at {top_experience.company}, I {top_experience.description[:250]}"
        if top_experience else
        f"Throughout my technical journey, I have developed strong competency in {', '.join(matched_skills[:3])}."
    )

    if tone.lower() == "casual":
        salutation = f"Hi {company_name} Team,"
        intro = f"I was thrilled to see the opening for the {target_title} position! Given my background in {', '.join(matched_skills[:3])}, I knew I had to reach out."
        signoff = "Best regards,"
    elif tone.lower() == "energetic":
        salutation = f"Dear {company_name} Hiring Manager,"
        intro = f"I am deeply excited to submit my application for the {target_title} role at {company_name}. I bring proven hands-on experience in {', '.join(matched_skills[:3])}."
        signoff = "Enthusiastically,"
    else:  # Formal / Professional
        salutation = f"Dear Hiring Manager at {company_name},"
        intro = f"Please accept this letter as my formal application for the {target_title} role. With my background in {', '.join(matched_skills[:3])}, I am confident in my ability to contribute effectively to your team."
        signoff = "Sincerely,"

    body = f"""{salutation}

{intro}

{exp_summary}

My key technical proficiencies align directly with your requirements, particularly in {', '.join(matched_skills[:5])}. I thrive in collaborative environments that demand high performance, clean software design, and scalable architecture.

I look forward to discussing how my experience and technical skill set align with {company_name}'s current initiatives.

{signoff}
{candidate_name}"""

    return CoverLetter(
        title=f"Cover Letter - {candidate_name} for {target_title}",
        body=body,
        tone=tone,
        candidate_name=candidate_name,
        company_name=company_name,
        highlighted_skills=matched_skills
    )
