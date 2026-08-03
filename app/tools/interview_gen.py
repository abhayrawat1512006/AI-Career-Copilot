import logging
from typing import List
from app.parsing.schemas import Resume, JobDescription, InterviewQuestion

logger = logging.getLogger(__name__)

def generate_interview_questions(resume: Resume, jd: JobDescription, count: int = 5) -> List[InterviewQuestion]:
    """
    Generates targeted interview questions spanning Technical, System Design, Behavioral, and Project topics.
    """
    questions: List[InterviewQuestion] = []
    
    # 1. Technical Skill Question
    top_skill = resume.skills[0] if resume.skills else "Python"
    questions.append(InterviewQuestion(
        question=f"Can you explain how you utilize {top_skill} in your day-to-day development workflow, particularly regarding performance optimization?",
        category="Technical",
        context=f"Selected because {top_skill} is highlighted in your resume and required for {jd.title}.",
        sample_answer_outline=[
            f"Define core architecture pattern in {top_skill}",
            "Discuss memory/concurrency optimization techniques",
            "Provide concrete metric or result from past experience"
        ]
    ))
    
    # 2. System Design / Architecture Question
    jd_req = jd.required_skills[1] if len(jd.required_skills) > 1 else "API design"
    questions.append(InterviewQuestion(
        question=f"How would you architect a scalable system utilizing {jd_req} to handle high concurrency and data persistence?",
        category="System Design",
        context=f"Focuses on target JD requirement for {jd_req}.",
        sample_answer_outline=[
            "Outline high-level system components (API Gateway, Workers, Database)",
            "Explain caching strategy and load balancing",
            "Address failure modes, retries, and data consistency"
        ]
    ))
    
    # 3. Project Deep Dive Question
    proj_name = resume.projects[0].name if resume.projects else "your major software project"
    questions.append(InterviewQuestion(
        question=f"In '{proj_name}', what was the hardest technical bottleneck you encountered and how did you resolve it?",
        category="Project Deep-Dive",
        context=f"Directly references project '{proj_name}' from candidate resume.",
        sample_answer_outline=[
            "Describe original bottleneck (latency, state synchronization, or scalability)",
            "Explain root cause analysis and tools used (profilers, logs)",
            "Detail final resolution and key lessons learned"
        ]
    ))
    
    # 4. Behavioral STAR Method Question
    questions.append(InterviewQuestion(
        question="Describe a situation where project requirements changed rapidly midway through development. How did you adapt?",
        category="Behavioral",
        context="Evaluates adaptability and communication skills required for hiring.",
        sample_answer_outline=[
            "Situation: Frame context and tight deadline",
            "Task: Identify core deliverable impact",
            "Action: Prioritized features and re-aligned with stakeholders",
            "Result: Successful delivery on schedule"
        ]
    ))

    # 5. Gap/Learning Question
    if resume.skills and jd.required_skills:
        missing = [s for s in jd.required_skills if s.lower() not in [r.lower() for r in resume.skills]]
        target_gap = missing[0] if missing else jd.required_skills[0]
        questions.append(InterviewQuestion(
            question=f"This role requires experience with {target_gap}. What is your familiarity with this technology and how quickly can you onboard?",
            category="Technical Gap",
            context=f"Addresses key job requirement '{target_gap}'.",
            sample_answer_outline=[
                "Acknowledge current level of experience candidly",
                "Draw parallel with similar tools/frameworks you already master",
                "Outline concrete 2-week learning plan"
            ]
        ))

    return questions[:count]
