import logging
from typing import Dict, Any, List
from app.parsing.schemas import Resume, JobDescription
from app.agent.planner import generate_execution_plan
from app.agent.react_agent import ReActAgent

logger = logging.getLogger(__name__)

class GraphOrchestrator:
    """
    Graph-style Orchestrator (Intent Router -> Execution Plan Node -> Tool Nodes -> Response Composer Node).
    Simulates LangGraph flow architecture cleanly.
    """
    def __init__(self, resume: Resume, jd: JobDescription):
        self.resume = resume
        self.jd = jd

    def route_intent(self, user_request: str) -> str:
        """Node 1: Intent Classification Router."""
        req_low = user_request.lower()
        if "chat" in req_low or "explain" in req_low or "advice" in req_low:
            return "chat_flow"
        elif any(w in req_low for w in ["all", "everything", "apply", "full", "analyze"]):
            return "full_suite_flow"
        else:
            return "targeted_tool_flow"

    def execute(self, user_request: str) -> Dict[str, Any]:
        """Runs the complete Graph Orchestration pipeline."""
        # 1. Intent Router Node
        intent = self.route_intent(user_request)
        
        # 2. Planning Node
        plan = generate_execution_plan(user_request)
        
        # 3. Execution Node (via ReAct Agent Engine)
        agent = ReActAgent(self.resume, self.jd)
        agent_res = agent.run(user_request)
        
        # 4. Response Composer Node
        ats_score = agent_res["results"].get("ats_score", {})
        
        composed_summary = (
            f"### Career Guidance Orchestration Report\n"
            f"**Intent Classified**: `{intent.upper()}`\n"
            f"**ATS Compatibility**: {ats_score.get('overall_score', 0)}%\n\n"
            f"**Key Strengths**: {', '.join(ats_score.get('matched_skills', [])[:4])}\n"
            f"**Skill Gaps Identified**: {', '.join(ats_score.get('missing_skills', [])[:4])}\n"
        )
        
        return {
            "intent": intent,
            "execution_plan": plan.to_dict(),
            "trajectory": agent_res["trajectory"],
            "tool_outputs": agent_res["results"],
            "composed_summary": composed_summary
        }
