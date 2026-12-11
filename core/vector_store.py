import numpy as np


class VectorStore:
    """Tiny in-memory vector index. Plenty for one PDF, so no FAISS/Chroma needed."""

    def __init__(self, chunks, vectors):
        self.chunks = chunks
        self.vectors = np.asarray(vectors)

    def search(self, query_vector, k):
        scores = self.vectors @ query_vector          # cosine similarity (vectors are normalized)
        best = np.argsort(scores)[::-1][:k]           # indices of the k highest scores
        return [{**self.chunks[i], "score": float(scores[i])} for i in best]
