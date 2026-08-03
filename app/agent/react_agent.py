import logging
from typing import Dict, Any, List, Optional
from app.parsing.schemas import Resume, JobDescription
from app.tools.ats_scorer import calculate_ats_score
from app.tools.cover_letter import generate_cover_letter
from app.tools.interview_gen import generate_interview_questions
from app.tools.roadmap_gen import generate_roadmap

logger = logging.getLogger(__name__)

class ReActAgent:
    """
    ReAct (Reasoning + Acting) Agent implementation built from scratch.
    Loop: Thought -> Decision -> Tool Action -> Observation -> Final Answer.
    """
    def __init__(self, resume: Resume, jd: JobDescription):
        self.resume = resume
        self.jd = jd
        self.trajectory: List[Dict[str, Any]] = []

    def run(self, user_prompt: str) -> Dict[str, Any]:
        """Runs the ReAct reasoning loop across tools."""
        self.trajectory.clear()
        prompt_low = user_prompt.lower()
        
        # Step 1: Initial Thought
        thought_1 = f"User asked: '{user_prompt}'. I need to evaluate the candidate's ATS match first to ground my recommendations."
        self.trajectory.append({"step": 1, "type": "thought", "content": thought_1})

        # Action 1: ATS Scorer
        self.trajectory.append({"step": 2, "type": "action", "tool": "ats_scorer", "input": {"resume": self.resume.candidate_name, "jd": self.jd.title}})
        ats_res = calculate_ats_score(self.resume, self.jd)
        obs_1 = f"ATS Score: {ats_res.overall_score}/100. Matched skills: {', '.join(ats_res.matched_skills[:4])}. Missing skills: {', '.join(ats_res.missing_skills[:4])}."
        self.trajectory.append({"step": 3, "type": "observation", "content": obs_1})

        tool_outputs = {"ats_score": ats_res.model_dump()}

        # Decision on subsequent tools based on prompt intent
        if any(w in prompt_low for w in ["cover letter", "letter", "apply", "everything"]):
            thought_2 = "User requested a cover letter. I will invoke the cover letter tool with formal tone."
            self.trajectory.append({"step": 4, "type": "thought", "content": thought_2})
            self.trajectory.append({"step": 5, "type": "action", "tool": "cover_letter_generator", "input": {"tone": "Formal"}})
            cl_res = generate_cover_letter(self.resume, self.jd, tone="Formal")
            self.trajectory.append({"step": 6, "type": "observation", "content": f"Generated cover letter of {len(cl_res.body)} characters."})
            tool_outputs["cover_letter"] = cl_res.model_dump()

        if any(w in prompt_low for w in ["interview", "question", "prepare", "apply", "everything"]):
            thought_3 = "User needs interview preparation. I will invoke the interview question generator."
            self.trajectory.append({"step": 7, "type": "thought", "content": thought_3})
            self.trajectory.append({"step": 8, "type": "action", "tool": "interview_question_generator", "input": {"count": 5}})
            iq_res = generate_interview_questions(self.resume, self.jd, count=5)
            self.trajectory.append({"step": 9, "type": "observation", "content": f"Generated {len(iq_res)} targeted interview questions."})
            tool_outputs["interview_questions"] = [q.model_dump() for q in iq_res]

        if any(w in prompt_low for w in ["roadmap", "skill", "learn", "gap", "apply", "everything"]):
            thought_4 = "User has missing skill gaps. I will generate a structured learning roadmap."
            self.trajectory.append({"step": 10, "type": "thought", "content": thought_4})
            self.trajectory.append({"step": 11, "type": "action", "tool": "learning_roadmap_generator", "input": {"missing_skills": ats_res.missing_skills}})
            map_res = generate_roadmap(ats_res.missing_skills, target_role=self.jd.title)
            self.trajectory.append({"step": 12, "type": "observation", "content": f"Generated roadmap spanning {map_res.total_estimated_weeks} weeks."})
            tool_outputs["learning_roadmap"] = map_res.model_dump()

        # Final Response Composition
        final_thought = "All required actions have been executed. Synthesizing final response trajectory."
        self.trajectory.append({"step": 13, "type": "thought", "content": final_thought})
        
        return {
            "user_prompt": user_prompt,
            "trajectory": self.trajectory,
            "results": tool_outputs
        }
