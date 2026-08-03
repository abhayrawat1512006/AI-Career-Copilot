import os
import logging
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, File, UploadFile, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.db.session import init_db, get_db
from app.api.auth import get_current_user_email
from app.api.middleware import ObservabilityTracingMiddleware
from app.parsing.pdf_parser import extract_text_from_pdf
from app.parsing.section_extractor import parse_resume_heuristics, parse_jd_heuristics
from app.parsing.schemas import Resume, JobDescription
from app.tools.ats_scorer import calculate_ats_score
from app.tools.cover_letter import generate_cover_letter
from app.tools.interview_gen import generate_interview_questions
from app.tools.roadmap_gen import generate_roadmap
from app.tools.resume_tailorer import generate_tailored_resume
from app.agent.graph_orchestrator import GraphOrchestrator
from app.agent.chat import ResumeChatEngine
from app.mcp.mcp_server import CareerToolsMCPServer
from app.mcp.external_mcp import ExternalLiveJobMCPServer
from app.multimodal.vision_ocr import extract_text_from_scanned_image
from app.multimodal.voice_interview import VoiceMockInterviewEngine, evaluate_candidate_answer
from app.models.router import MultiProviderLLMRouter
from app.models.finetuned_ats import FinetunedATSScorerPredictor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("career-copilot")

app = FastAPI(
    title="AI Career Copilot API",
    description="Agentic resume parsing, ATS scoring, RAG matching, tailored resume generation, voice mock interviews, and MCP tools.",
    version="1.0.0"
)

# Middleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(ObservabilityTracingMiddleware)

# Initialize DB
init_db()

# Internal instances
mcp_server = CareerToolsMCPServer()
external_mcp_server = ExternalLiveJobMCPServer()
llm_router = MultiProviderLLMRouter()
fast_predictor = FinetunedATSScorerPredictor()

# Static Web UI mounting if available
ui_dir = os.path.join(os.path.dirname(__file__), "..", "ui")
if os.path.exists(ui_dir):
    app.mount("/static", StaticFiles(directory=ui_dir), name="static")


# Pydantic API Request Payloads
class AnalyzeRequest(BaseModel):
    resume_text: str
    job_description_text: str
    target_job_title: Optional[str] = "Target Role"
    prompt: Optional[str] = "Analyze my resume against this job description and generate career recommendations."

class TailorResumeRequest(BaseModel):
    resume_text: str
    job_description_text: str
    target_job_title: Optional[str] = "Target Role"

class EvaluateAnswerRequest(BaseModel):
    question: str
    user_answer: str

class ChatRequest(BaseModel):
    resume_text: str
    job_description_text: Optional[str] = None
    query: str


@app.get("/health", tags=["System"])
def health_check():
    """Health check endpoint confirming API status and active modules."""
    return {
        "status": "online",
        "service": "AI Career Copilot API",
        "version": "1.0.0",
        "modules": {
            "rag_matching": "enabled",
            "ats_scorer": "enabled",
            "resume_tailorer": "enabled",
            "mcp_server": "enabled",
            "voice_mock_interview": "enabled",
            "vision_ocr": "enabled",
            "llm_router": "enabled"
        }
    }


@app.get("/", response_class=HTMLResponse, tags=["Dashboard"])
def read_root():
    """Serves the interactive web UI dashboard."""
    ui_index = os.path.join(ui_dir, "index.html")
    if os.path.exists(ui_index):
        with open(ui_index, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>AI Career Copilot API is running. Visit <a href='/docs'>/docs</a> for Swagger specs.</h1>"


@app.post("/api/analyze", tags=["Core Analysis"])
def analyze_resume_and_jd(
    payload: AnalyzeRequest,
    current_user: str = Depends(get_current_user_email)
):
    """
    Core agentic orchestration pipeline:
    Parses resume + JD, computes ATS match, executes agent graph, and returns career guidance payload.
    """
    resume = parse_resume_heuristics(payload.resume_text)
    jd = parse_jd_heuristics(payload.job_description_text, title=payload.target_job_title or "Target Position")
    
    orchestrator = GraphOrchestrator(resume, jd)
    result = orchestrator.execute(payload.prompt or "Full career analysis")
    
    # Fast baseline comparison
    fast_score = fast_predictor.predict_score(resume.skills, jd.required_skills)
    result["fast_finetuned_predicted_ats_score"] = fast_score

    return {
        "user_email": current_user,
        "parsed_resume": resume.model_dump(),
        "parsed_jd": jd.model_dump(),
        "orchestration_output": result
    }


@app.post("/api/tailor-resume", tags=["Resume Optimization"])
def tailor_resume_for_jd(payload: TailorResumeRequest):
    """
    Generates a tailored ATS-optimized resume directly customized for the provided Job Description.
    """
    resume = parse_resume_heuristics(payload.resume_text)
    jd = parse_jd_heuristics(payload.job_description_text, title=payload.target_job_title or "Target Position")
    
    tailored_result = generate_tailored_resume(resume, jd)
    return tailored_result


@app.post("/api/parse-pdf", tags=["Parsing"])
async def parse_pdf_upload(file: UploadFile = File(...)):
    """Uploads a PDF/Text resume and returns extracted text and structured JSON."""
    content = await file.read()
    filename = file.filename.lower()
    
    if filename.endswith(".pdf"):
        extracted_text = extract_text_from_pdf(content)
    else:
        try:
            extracted_text = content.decode("utf-8", errors="ignore")
        except Exception:
            extracted_text = extract_text_from_pdf(content)
            
    parsed = parse_resume_heuristics(extracted_text)
    return {
        "filename": file.filename,
        "extracted_raw_text": extracted_text,
        "parsed_resume": parsed.model_dump()
    }


@app.post("/api/parse-file", tags=["Parsing"])
async def parse_any_file_upload(file: UploadFile = File(...)):
    """Uploads any file (PDF, TXT, DOCX) and returns extracted plain text."""
    content = await file.read()
    filename = file.filename.lower()
    
    if filename.endswith(".pdf"):
        extracted_text = extract_text_from_pdf(content)
    else:
        try:
            extracted_text = content.decode("utf-8", errors="ignore")
        except Exception:
            extracted_text = extract_text_from_pdf(content)

    return {
        "filename": file.filename,
        "text": extracted_text
    }


@app.post("/api/parse-vision-ocr", tags=["Multimodal"])
async def parse_scanned_resume_vision(file: UploadFile = File(...)):
    """Uploads scanned image resume and uses Vision OCR engine for section extraction."""
    content = await file.read()
    ocr_result = extract_text_from_scanned_image(content)
    return ocr_result


@app.post("/api/chat", tags=["Agent Chat"])
def chat_with_resume(payload: ChatRequest):
    """Streams conversational AI guidance grounded in candidate resume and target JD context."""
    resume = parse_resume_heuristics(payload.resume_text)
    jd = parse_jd_heuristics(payload.job_description_text or "") if payload.job_description_text else None
    
    chat_engine = ResumeChatEngine(resume, jd)
    
    return StreamingResponse(
        chat_engine.chat_stream(payload.query),
        media_type="text/plain"
    )


@app.get("/api/mcp/tools", tags=["MCP Server"])
def list_mcp_tools():
    """Lists registered Model Context Protocol tools exposed by Career Copilot MCP server."""
    internal = mcp_server.list_tools()
    external = external_mcp_server.list_tools()
    return {
        "mcp_server_status": "active",
        "internal_tools": internal,
        "external_tools": external
    }


@app.post("/api/mock-interview/start", tags=["Voice Interview"])
def start_mock_interview(payload: AnalyzeRequest):
    """Starts interactive voice mock interview generating custom questions based on candidate resume and target JD."""
    resume = parse_resume_heuristics(payload.resume_text)
    jd = parse_jd_heuristics(payload.job_description_text, title=payload.target_job_title or "Target Position")
    
    questions = generate_interview_questions(resume, jd, count=5)
    
    return {
        "session_status": "started",
        "questions": [q.model_dump() for q in questions]
    }


@app.post("/api/mock-interview/evaluate-answer", tags=["Voice Interview"])
def evaluate_interview_answer(payload: EvaluateAnswerRequest):
    """
    Evaluates candidate's actual spoken/typed answer dynamically against the interview question.
    Calculates technical depth, clarity score, strengths, and missing concepts based on the exact user answer.
    """
    evaluation = evaluate_candidate_answer(payload.question, payload.user_answer)
    return evaluation
