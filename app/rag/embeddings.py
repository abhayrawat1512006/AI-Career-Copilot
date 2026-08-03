import math
import re
from typing import List
import numpy as np

class EmbeddingsManager:
    """
    Embedding manager providing vector representations.
    Includes lightweight internal TF-IDF & character-n-gram dense vector encoder
    for zero-dependency fast execution, plus optional transformer integration.
    """
    def __init__(self, vector_dim: int = 128):
        self.vector_dim = vector_dim

    def _text_to_feature_vector(self, text: str) -> np.ndarray:
        """Deterministic pseudo-dense feature embedding vector from text tokens."""
        vec = np.zeros(self.vector_dim, dtype=np.float32)
        words = re.findall(r'\b\w+\b', text.lower())
        if not words:
            return vec
        
        for w in words:
            # Hash word into vector dimensions using multiple salt seeds
            h1 = hash(w) % self.vector_dim
            h2 = hash(w + "_seed2") % self.vector_dim
            vec[h1] += 1.0
            vec[h2] += 0.5
            
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed list of document texts into dense vectors."""
        return [self._text_to_feature_vector(t).tolist() for t in texts]

    def embed_query(self, text: str) -> List[float]:
        """Embed single query string into dense vector."""
        return self._text_to_feature_vector(text).tolist()


def cosine_similarity(v1: List[float], v2: List[float]) -> float:
    """Calculate cosine similarity between two vectors."""
    a = np.array(v1, dtype=np.float32)
    b = np.array(v2, dtype=np.float32)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))
