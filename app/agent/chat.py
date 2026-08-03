import logging
from typing import Generator, Dict, Any, List, Optional
from app.parsing.schemas import Resume, JobDescription
from app.rag.vector_store import SimpleVectorStore

logger = logging.getLogger(__name__)

class ResumeChatEngine:
    """
    RAG-grounded conversational chat assistant for resume optimization & career coaching.
    """
    def __init__(self, resume: Resume, jd: Optional[JobDescription] = None):
        self.resume = resume
        self.jd = jd
        self.vector_store = SimpleVectorStore()
        self._index_context()

    def _index_context(self):
        """Index resume and JD into vector store for RAG grounding."""
        chunks = []
        if self.resume.skills:
            chunks.append(f"Candidate Skills: {', '.join(self.resume.skills)}")
        for exp in self.resume.experience:
            chunks.append(f"Work Experience at {exp.company} ({exp.title}): {exp.description}")
        for proj in self.resume.projects:
            chunks.append(f"Project {proj.name}: {proj.description} Stack: {', '.join(proj.technologies)}")
        if self.jd:
            chunks.append(f"Target Role: {self.jd.title}. Required Skills: {', '.join(self.jd.required_skills)}")

        self.vector_store.add_texts(chunks)

    def chat_stream(self, user_query: str) -> Generator[str, None, None]:
        """Streams grounded chat response for user query."""
        relevant_docs = self.vector_store.similarity_search_with_score(user_query, k=3)
        context = "\n".join(f"- {d['text']}" for d in relevant_docs)

        query_low = user_query.lower()
        
        # Rule & context driven response generator
        if "project" in query_low:
            response = (
                f"Based on your resume context:\n{context}\n\n"
                "To enhance your projects section for higher impact:\n"
                "1. Quantify achievements with metrics (e.g. 'Reduced latency by 35%').\n"
                "2. Explicitly specify your architecture design decisions and tech stack.\n"
                "3. Include links to live GitHub repos or live demo deployments."
            )
        elif "skill" in query_low or "missing" in query_low:
            missing = [s for s in (self.jd.required_skills if self.jd else []) if s.lower() not in [r.lower() for r in self.resume.skills]]
            response = (
                f"Looking at your target requirements:\n"
                f"Currently, your strongest skills match: {', '.join(self.resume.skills[:4])}.\n"
                f"Key areas to emphasize or learn: {', '.join(missing if missing else ['Cloud Architecture', 'System Monitoring'])}.\n"
                "I recommend adding 1-2 bullet points showcasing practical application of these technologies."
            )
        elif "experience" in query_low or "bullet" in query_low:
            response = (
                "Here is an optimized bullet point template for your experience section:\n"
                "• *'Designed and implemented [Feature/System] using [Technology], achieving [Quantifiable Outcome] across [Scale/Users].'* \n"
                "Make sure to lead with strong action verbs like *Engineered, Spearheaded, Architected, or Streamlined*."
            )
        else:
            response = (
                f"Regarding your query about '{user_query}':\n"
                f"Grounding in your candidate background as {self.resume.candidate_name}:\n"
                f"You have solid foundational experience in {', '.join(self.resume.skills[:3])}. "
                "I recommend aligning your technical summary directly with key deliverables and highlighting your top technical outcomes."
            )

        # Stream chunk by chunk
        words = response.split(" ")
        for i in range(0, len(words), 3):
            chunk = " ".join(words[i:i+3]) + " "
            yield chunk
