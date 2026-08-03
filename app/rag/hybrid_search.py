import math
import re
from typing import List, Dict, Any
from app.rag.vector_store import SimpleVectorStore
from app.parsing.schemas import Resume, JobDescription

class BM25Ranker:
    """Lightweight BM25 keyword scoring engine for exact & skill term matching."""
    def __init__(self, corpus: List[str], k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.doc_tokens = [self._tokenize(doc) for doc in corpus]
        self.doc_lens = [len(tokens) for tokens in self.doc_tokens]
        self.avg_doc_len = sum(self.doc_lens) / max(len(self.doc_lens), 1)
        self.df: Dict[str, int] = {}
        
        for tokens in self.doc_tokens:
            for token in set(tokens):
                self.df[token] = self.df.get(token, 0) + 1

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r'\b\w+\b', text.lower())

    def get_scores(self, query: str) -> List[float]:
        query_tokens = self._tokenize(query)
        num_docs = len(self.corpus)
        scores = [0.0] * num_docs
        
        for token in query_tokens:
            if token not in self.df:
                continue
            # Calculate IDF
            n_q = self.df[token]
            idf = math.log((num_docs - n_q + 0.5) / (n_q + 0.5) + 1.0)
            
            for idx, doc_tokens in enumerate(self.doc_tokens):
                tf = doc_tokens.count(token)
                if tf == 0:
                    continue
                denom = tf + self.k1 * (1 - self.b + self.b * (self.doc_lens[idx] / max(self.avg_doc_len, 1)))
                score = idf * (tf * (self.k1 + 1)) / denom
                scores[idx] += score
                
        return scores


def hybrid_match_resume_to_jd(resume: Resume, jd: JobDescription, alpha: float = 0.5) -> Dict[str, Any]:
    """
    Computes hybrid BM25 + dense vector similarity match between resume sections and job description.
    Alpha controls weight between keyword match (BM25) and semantic match (Embeddings).
    """
    # 1. Break resume into chunks
    chunks = []
    chunk_metas = []
    
    if resume.skills:
        chunks.append(f"Skills: {', '.join(resume.skills)}")
        chunk_metas.append({"section": "skills"})
        
    for exp in resume.experience:
        text = f"Experience at {exp.company} as {exp.title}: {exp.description} Technologies: {', '.join(exp.technologies)}"
        chunks.append(text)
        chunk_metas.append({"section": "experience", "title": exp.title})
        
    for proj in resume.projects:
        text = f"Project {proj.name}: {proj.description} Stack: {', '.join(proj.technologies)}"
        chunks.append(text)
        chunk_metas.append({"section": "projects", "name": proj.name})
        
    for edu in resume.education:
        text = f"Education {edu.degree} at {edu.institution} {edu.details or ''}"
        chunks.append(text)
        chunk_metas.append({"section": "education"})
        
    if not chunks:
        chunks = [resume.raw_text[:1000]]
        chunk_metas = [{"section": "full_text"}]

    # 2. Dense Vector Store Similarity
    vstore = SimpleVectorStore()
    vstore.add_texts(chunks, metadatas=chunk_metas)
    
    query = f"{jd.title} required skills: {', '.join(jd.required_skills)} responsibilities: {', '.join(jd.responsibilities)}"
    vector_results = vstore.similarity_search_with_score(query, k=len(chunks))
    
    # 3. BM25 Keyword Search Scores
    bm25 = BM25Ranker(chunks)
    bm25_raw_scores = bm25.get_scores(query)
    max_bm25 = max(bm25_raw_scores) if max(bm25_raw_scores) > 0 else 1.0
    bm25_norm_scores = [s / max_bm25 for s in bm25_raw_scores]

    # Map scores back to chunks
    chunk_scores = []
    for idx, (chunk, meta) in enumerate(zip(chunks, chunk_metas)):
        # Find matching vector score
        v_score = next((r["score"] for r in vector_results if r["text"] == chunk), 0.0)
        k_score = bm25_norm_scores[idx]
        
        hybrid_score = (1 - alpha) * k_score + alpha * v_score
        chunk_scores.append({
            "text": chunk,
            "section": meta.get("section"),
            "bm25_score": round(k_score, 4),
            "vector_score": round(v_score, 4),
            "hybrid_score": round(hybrid_score, 4)
        })

    chunk_scores.sort(key=lambda x: x["hybrid_score"], reverse=True)
    avg_hybrid = sum(c["hybrid_score"] for c in chunk_scores) / max(len(chunk_scores), 1)

    return {
        "overall_hybrid_score": round(avg_hybrid * 100, 2),
        "ranked_sections": chunk_scores
    }
