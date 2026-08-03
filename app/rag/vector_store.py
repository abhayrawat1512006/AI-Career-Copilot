import uuid
from typing import List, Dict, Any, Optional
from app.rag.embeddings import EmbeddingsManager, cosine_similarity

class SimpleVectorStore:
    """
    In-memory / persistent vector index for embedding storage and similarity search.
    Provides ChromaDB compatible interface and high performance fallback.
    """
    def __init__(self):
        self.embeddings_mgr = EmbeddingsManager()
        self.documents: Dict[str, Dict[str, Any]] = {}

    def add_texts(self, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None, ids: Optional[List[str]] = None) -> List[str]:
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in texts]
        if metadatas is None:
            metadatas = [{} for _ in texts]
            
        embeddings = self.embeddings_mgr.embed_documents(texts)
        for doc_id, text, meta, emb in zip(ids, texts, metadatas, embeddings):
            self.documents[doc_id] = {
                "id": doc_id,
                "text": text,
                "metadata": meta,
                "embedding": emb
            }
        return ids

    def similarity_search_with_score(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        query_emb = self.embeddings_mgr.embed_query(query)
        results = []
        for doc in self.documents.values():
            score = cosine_similarity(query_emb, doc["embedding"])
            results.append({
                "id": doc["id"],
                "text": doc["text"],
                "metadata": doc["metadata"],
                "score": score
            })
            
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:k]

    def clear(self):
        self.documents.clear()
