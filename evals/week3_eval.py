import sys
import os
import logging
from typing import Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.parsing.section_extractor import parse_resume_heuristics, parse_jd_heuristics
from app.agent.graph_orchestrator import GraphOrchestrator
from app.mcp.mcp_client import MCPClient

logger = logging.getLogger(__name__)

def run_week3_eval() -> Dict[str, Any]:
    logger.info("--- Starting Week 3 Evals: Agent Orchestration & MCP Dispatching ---")

    resume_text = "Taylor Code\nSkills: Python, TypeScript, Docker.\nExperience: Software Engineer."
    jd_text = "Backend Engineer\nRequired Skills: Python, Docker, Kubernetes."

    resume = parse_resume_heuristics(resume_text)
    jd = parse_jd_heuristics(jd_text, title="Backend Engineer")

    checks = []

    # 1. Graph Intent Router Test
    orchestrator = GraphOrchestrator(resume, jd)
    intent = orchestrator.route_intent("Analyze my resume and write a cover letter")
    checks.append({"component": "LangGraph Intent Router", "test": "Full Suite Intent Classification", "passed": (intent == "full_suite_flow")})

    # 2. ReAct Trajectory Log Test
    exec_res = orchestrator.execute("Generate interview questions and ATS score")
    trajectory = exec_res.get("trajectory", [])
    has_thoughts = any(t.get("type") == "thought" for t in trajectory)
    has_actions = any(t.get("type") == "action" for t in trajectory)
    has_obs = any(t.get("type") == "observation" for t in trajectory)
    checks.append({"component": "ReAct Reasoning Loop", "test": "Thought-Action-Observation Integrity", "passed": (has_thoughts and has_actions and has_obs)})

    # 3. MCP Tool Registry Test
    mcp_client = MCPClient()
    tools = mcp_client.discover_tools()
    has_ats_mcp = any(t["name"] == "calculate_ats_score" for t in tools)
    checks.append({"component": "MCP Protocol Server", "test": "Tool Discovery & Schema Exposure", "passed": has_ats_mcp})

    passed_cnt = sum(1 for c in checks if c["passed"])
    return {
        "suite": "Week 3 - Agent Orchestration & MCP Protocol",
        "total_cases": len(checks),
        "passed_cases": passed_cnt,
        "accuracy_pct": round((passed_cnt / len(checks)) * 100.0, 1),
        "cases": checks
    }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print(run_week3_eval())
