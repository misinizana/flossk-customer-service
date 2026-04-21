import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-base-en-v1.5")


def embed(texts):
    """Encode texts to float32 vectors for FAISS."""
    arr = model.encode(texts, convert_to_numpy=True)
    return np.asarray(arr, dtype=np.float32) # FAISS (Facebook AI Similarity Search) supports float32
