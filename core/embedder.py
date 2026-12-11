import numpy as np
import ollama

import config

BATCH_SIZE = 32


def embed_texts(texts, is_query=False):
    """Convert strings to normalized vectors using Ollama (no PyTorch needed).

    nomic-embed-text works best with these prefixes.
    """
    prefix = "search_query: " if is_query else "search_document: "
    vectors = []
    for i in range(0, len(texts), BATCH_SIZE):
        batch = [prefix + t for t in texts[i:i + BATCH_SIZE]]
        response = ollama.embed(model=config.EMBED_MODEL, input=batch)
        vectors.extend(response["embeddings"])

    vectors = np.array(vectors, dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.maximum(norms, 1e-12)  # normalized, so dot product = cosine similarity
