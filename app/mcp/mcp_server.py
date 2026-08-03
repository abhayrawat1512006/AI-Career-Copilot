import json
import logging
from typing import Dict, Any, List
from app.parsing.schemas import Resume, JobDescription
from app.tools.ats_scorer import calculate_ats_score
from app.tools.cover_letter import generate_cover_letter
from app.tools.interview_gen import generate_interview_questions
from app.tools.roadmap_gen import generate_roadmap

logger = logging.getLogger(__name__)

class CareerToolsMCPServer:
    """
    Internal MCP Server implementing Model Context Protocol standard interfaces.
    Exposes career copilot tools as discoverable, callable MCP resources.
    """
    def __init__(self):
        self.tools_registry = {
            "calculate_ats_score": self._ats_tool,
            "generate_cover_letter": self._cover_letter_tool,
            "generate_interview_questions": self._interview_tool,
            "generate_learning_roadmap": self._roadmap_tool
        }

    def list_tools(self) -> List[Dict[str, Any]]:
        """MCP list_tools protocol response."""
        return [
            {
                "name": "calculate_ats_score",
                "description": "Computes composite ATS match score, keyword coverage, and section breakdown.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "resume": {"type": "object", "description": "Parsed Resume dict"},
                        "jd": {"type": "object", "description": "Parsed JobDescription dict"}
                    },
                    "required": ["resume", "jd"]
                }
            },
            {
                "name": "generate_cover_letter",
                "description": "Generates a grounded, tone-controlled cover letter.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "resume": {"type": "object"},
                        "jd": {"type": "object"},
                        "tone": {"type": "string", "enum": ["Formal", "Casual", "Energetic"]}
                    },
                    "required": ["resume", "jd"]
                }
            },
            {
                "name": "generate_interview_questions",
                "description": "Generates technical, behavioral, and project interview questions.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "resume": {"type": "object"},
                        "jd": {"type": "object"},
                        "count": {"type": "integer", "default": 5}
                    },
                    "required": ["resume", "jd"]
                }
            },
            {
                "name": "generate_learning_roadmap",
                "description": "Generates a structured learning roadmap for missing skills.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "missing_skills": {"type": "array", "items": {"type": "string"}},
                        "target_role": {"type": "string"}
                    },
                    "required": ["missing_skills"]
                }
            }
        ]

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """MCP call_tool protocol handler."""
        if tool_name not in self.tools_registry:
            raise ValueError(f"Tool '{tool_name}' not registered on MCP Server.")
        return self.tools_registry[tool_name](arguments)

    def _ats_tool(self, args: Dict[str, Any]) -> Dict[str, Any]:
        resume = Resume(**args["resume"])
        jd = JobDescription(**args["jd"])
        res = calculate_ats_score(resume, jd)
        return {"content": [{"type": "json", "json": res.model_dump()}]}

    def _cover_letter_tool(self, args: Dict[str, Any]) -> Dict[str, Any]:
        resume = Resume(**args["resume"])
        jd = JobDescription(**args["jd"])
        tone = args.get("tone", "Formal")
        res = generate_cover_letter(resume, jd, tone=tone)
        return {"content": [{"type": "json", "json": res.model_dump()}]}

    def _interview_tool(self, args: Dict[str, Any]) -> Dict[str, Any]:
        resume = Resume(**args["resume"])
        jd = JobDescription(**args["jd"])
        count = args.get("count", 5)
        res = generate_interview_questions(resume, jd, count=count)
        return {"content": [{"type": "json", "json": [q.model_dump() for q in res]}]}

    def _roadmap_tool(self, args: Dict[str, Any]) -> Dict[str, Any]:
        missing_skills = args.get("missing_skills", [])
        target_role = args.get("target_role", "Specialist")
        res = generate_roadmap(missing_skills, target_role=target_role)
        return {"content": [{"type": "json", "json": res.model_dump()}]}
