import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class ExternalLiveJobMCPServer:
    """
    Second MCP Server exposing external live capabilities:
    1. Live job postings search API simulation
    2. Company background & tech stack scraper simulation
    """
    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "search_live_jobs",
                "description": "Searches external live job market postings matching candidate skills.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "keywords": {"type": "array", "items": {"type": "string"}},
                        "location": {"type": "string", "default": "Remote"}
                    },
                    "required": ["keywords"]
                }
            },
            {
                "name": "fetch_company_insights",
                "description": "Fetches target company background info, engineering culture, and recent news.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "company_name": {"type": "string"}
                    },
                    "required": ["company_name"]
                }
            }
        ]

    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name == "search_live_jobs":
            keywords = arguments.get("keywords", ["Software"])
            loc = arguments.get("location", "Remote")
            postings = [
                {
                    "job_title": f"Senior {keywords[0]} Engineer",
                    "company": "TechCorp Innovations",
                    "location": loc,
                    "salary_range": "$140,000 - $185,000",
                    "matching_skills": keywords[:3],
                    "apply_url": "https://careers.techcorp.example/jobs/101"
                },
                {
                    "job_title": f"Lead {keywords[0]} Architect",
                    "company": "CloudScale Systems",
                    "location": loc,
                    "salary_range": "$160,000 - $210,000",
                    "matching_skills": keywords[:2],
                    "apply_url": "https://careers.cloudscale.example/jobs/204"
                }
            ]
            return {"content": [{"type": "json", "json": postings}]}
            
        elif tool_name == "fetch_company_insights":
            comp = arguments.get("company_name", "Target Company")
            insights = {
                "company_name": comp,
                "domain": f"{comp.lower().replace(' ', '')}.com",
                "engineering_values": ["Continuous Delivery", "Open Source Collaboration", "Data-Driven Innovation"],
                "tech_stack": ["Python", "FastAPI", "PostgreSQL", "Docker", "Kubernetes", "React"],
                "recent_milestone": f"{comp} recently scaled its AI product line by 200% year-over-year."
            }
            return {"content": [{"type": "json", "json": insights}]}
            
        else:
            raise ValueError(f"Unknown external MCP tool: {tool_name}")
