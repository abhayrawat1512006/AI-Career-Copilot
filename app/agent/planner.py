from typing import List, Dict, Any

class PlanStep(BaseModel if 'BaseModel' in globals() else object):
    step_number: int
    tool_name: str
    rationale: str

class ExecutionPlan:
    def __init__(self, query: str, steps: List[Dict[str, Any]]):
        self.query = query
        self.steps = steps

    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_query": self.query,
            "total_steps": len(self.steps),
            "execution_plan": self.steps
        }


def generate_execution_plan(user_query: str) -> ExecutionPlan:
    """
    Decomposes user query into an upfront multi-step execution plan.
    """
    q_low = user_query.lower()
    steps = []
    step_id = 1

    steps.append({
        "step": step_id,
        "action": "parse_and_extract",
        "description": "Extract structured sections and skills from candidate resume and job description."
    })
    step_id += 1

    steps.append({
        "step": step_id,
        "action": "ats_score_analysis",
        "description": "Compute composite ATS compatibility score, keyword match, and semantic vector similarity."
    })
    step_id += 1

    if "cover letter" in q_low or "apply" in q_low or "all" in q_low or "everything" in q_low:
        steps.append({
            "step": step_id,
            "action": "generate_cover_letter",
            "description": "Generate a tone-controlled, grounded cover letter tailored to the job requirements."
        })
        step_id += 1

    if "interview" in q_low or "question" in q_low or "apply" in q_low or "all" in q_low or "everything" in q_low:
        steps.append({
            "step": step_id,
            "action": "generate_interview_questions",
            "description": "Generate technical, system design, and behavioral interview questions with answer rubrics."
        })
        step_id += 1

    if "roadmap" in q_low or "gap" in q_low or "skill" in q_low or "learn" in q_low or "apply" in q_low or "everything" in q_low:
        steps.append({
            "step": step_id,
            "action": "generate_roadmap",
            "description": "Generate a step-by-step learning roadmap to bridge identified skill gaps."
        })
        step_id += 1

    steps.append({
        "step": step_id,
        "action": "compose_final_summary",
        "description": "Synthesize all results into an actionable career guidance report."
    })

    return ExecutionPlan(user_query, steps)
