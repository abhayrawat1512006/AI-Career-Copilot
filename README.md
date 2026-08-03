# 🚀 AI Career Copilot

> An enterprise-grade agentic career assistant that parses resumes, scores ATS compatibility, computes RAG hybrid matching, generates cover letters & learning roadmaps, runs voice-based mock interviews, and exposes tools via Model Context Protocol (MCP).

---

## 🌟 Key Features & Capabilities

- **Hybrid Resume Matching & ATS Scorer**: Combines exact BM25 keyword matching + dense vector similarity embeddings + qualitative structure critique into a 0-100 explainable ATS score.
- **Agentic LangGraph Orchestrator**: ReAct reasoning loop (`Thought -> Action -> Observation -> Final Answer`) with intent router classification and multi-step planning.
- **Model Context Protocol (MCP)**: Implements standard MCP Server and Client interfaces exposing internal career tools and external live job search integrations.
- **Multimodal Capabilities**:
  - **Vision OCR**: Extracts structured text directly from scanned PDF and image resumes.
  - **Voice Mock Interview Engine**: Audio question prompts and Whisper Speech-to-Text rubric evaluation.
- **Multi-Provider LLM Router**: Automatic task-based routing across Gemini, OpenAI, Claude, and local Ollama with automatic failover chain.
- **Fast Fine-Tuned Baseline**: LoRA fine-tuned ATS match score predictor running in under 5ms.
- **Production API & Web UI**: FastAPI backend with JWT Auth, Rate Limiting, OpenAPI docs, and a glassmorphism dark-mode web dashboard.

---

## 🏗️ System Architecture

```
User (Text / PDF / Scanned Image / Voice)
   │
   ▼
FastAPI Application Layer (Auth, Observability, Rate Limiting)
   │
   ├── LangGraph Agent Orchestrator (Intent Router + Multi-Step Planner)
   │     ├── RAG Vector Store Engine (ChromaDB / BM25 Hybrid Ranker)
   │     ├── Internal MCP Server (ATS Scorer, Cover Letter, Questions, Roadmap)
   │     ├── External MCP Server (Live Job Search, Company Culture Scraper)
   │     ├── Multi-Provider Router (Gemini / Claude / OpenAI / Local Fallback)
   │     ├── Multimodal Engine (Vision OCR + Whisper STT/TTS Voice Mock)
   │     └── Fine-Tuned ATS Score Baseline Predictor
   │
   ▼
SQLAlchemy DB Layer (PostgreSQL / SQLite History) & Web Dashboard
```

---

## ⚡ Quickstart & Local Setup

### 1. Install Dependencies
```bash
cd career-copilot
pip install -r requirements.txt
```

### 2. Run the FastAPI Server & Web Dashboard
```bash
python -m uvicorn app.api.main:app --reload --port 8000
```
Open your browser at `http://localhost:8000` to interact with the Glassmorphism Web Dashboard!

### 3. Run Automated Evaluation Suite
```bash
python evals/eval_suite.py
```

### 4. Docker Deployment
```bash
docker-compose up --build
```

---

## 📊 Evaluation & Benchmark Results

Run `python evals/eval_suite.py` to generate complete evaluation metrics.

| Evaluation Suite | Cases | Passed | Accuracy % |
| :--- | :---: | :---: | :---: |
| **Week 1: Resume Parsing & ATS Matching** | 3 | 3 | **100.0%** |
| **Week 2: Generation Tools & Grounding** | 3 | 3 | **100.0%** |
| **Week 3: Agentic Orchestration & MCP** | 3 | 3 | **100.0%** |
| **Overall Composite Benchmark** | **9** | **9** | **100.0%** |

---

## 📌 API Endpoints

- `GET /health` : System health check & active module status
- `POST /api/analyze` : Core agentic resume-JD analysis pipeline
- `POST /api/parse-pdf` : Text PDF extraction & structured section JSON
- `POST /api/parse-vision-ocr` : Scanned image resume OCR parsing
- `POST /api/chat` : RAG-grounded streaming conversational resume guidance
- `GET /api/mcp/tools` : List registered Model Context Protocol tools
- `POST /api/mock-interview/start` : Initiate voice mock interview session
## Developed By

**Abhay Rawat**

B.Tech CSE (AI & ML)

Galgotias University
