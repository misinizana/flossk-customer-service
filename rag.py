import json
import os

import faiss
import numpy as np

from embeddings import embed

VECTOR_PATH = "vectorstore"

print("Loading vector store...")

index = faiss.read_index(f"{VECTOR_PATH}/index.faiss")

with open(f"{VECTOR_PATH}/metadata.json", "r", encoding="utf-8") as f:
    metadata = json.load(f)

print("Vector store ready")


def retrieve(query: str, k: int = 4):
    query_embedding = embed([query])
    query_embedding = np.ascontiguousarray(
        np.asarray(query_embedding, dtype=np.float32)
    )

    distances, indices = index.search(query_embedding, k)

    results = []
    for idx in indices[0]:
        if 0 <= idx < len(metadata):
            results.append(metadata[idx])

    return results