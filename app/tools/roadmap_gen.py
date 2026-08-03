import logging
from typing import List
from app.parsing.schemas import LearningRoadmap, LearningRoadmapStep

logger = logging.getLogger(__name__)

def generate_roadmap(missing_skills: List[str], target_role: str = "Target Specialist") -> LearningRoadmap:
    """
    Generates a structured, phased learning roadmap to bridge candidate skill gaps.
    """
    if not missing_skills:
        missing_skills = ["Advanced System Design", "Production Monitoring & Logging"]

    steps: List[LearningRoadmapStep] = []
    phase_counter = 1
    
    for skill in missing_skills:
        steps.append(LearningRoadmapStep(
            phase=phase_counter,
            topic=f"Mastery of {skill}",
            estimated_hours=15,
            resources=[
                f"Official {skill} Documentation & Guides",
                f"Interactive {skill} hands-on workshop / tutorial",
                f"Build a mini open-source project using {skill}"
            ],
            description=f"Gain functional proficiency in {skill}, understand core primitives, syntax, and production best practices."
        ))
        phase_counter += 1
        
    # Cap with integration capstone step
    steps.append(LearningRoadmapStep(
        phase=phase_counter,
        topic=f"Capstone Project: Full integration for {target_role}",
        estimated_hours=25,
        resources=[
            "GitHub Repository Showcase",
            "CI/CD deployment pipeline configuration"
        ],
        description=f"Combine all acquired skills ({', '.join(missing_skills[:3])}) into a production-ready portfolio project."
    ))

    total_hours = sum(s.estimated_hours for s in steps)
    estimated_weeks = max(1, round(total_hours / 15))

    return LearningRoadmap(
        target_role=target_role,
        total_estimated_weeks=estimated_weeks,
        missing_skills_covered=missing_skills,
        steps=steps
    )
