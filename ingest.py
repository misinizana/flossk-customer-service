# import json
# import os

# import faiss
# import numpy as np

# from embeddings import embed

# DATA_PATH = "data/flossk.json"
# VECTOR_PATH = "vectorstore"


# def _record_title(item: dict) -> str:
#     if item.get("title"):
#         return str(item["title"])
#     if item.get("page"):
#         return str(item["page"]).replace("-", " ").strip().title()
#     return "Untitled"


# def _record_text(item: dict) -> str:
#     title = _record_title(item)
#     body = (item.get("content") or "").strip()
#     if not body:
#         return title
#     return f"{title}\n\n{body}"


# def ingest():
#     print("📥 Loading dataset...")

#     with open(DATA_PATH, "r", encoding="utf-8") as f:
#         data = json.load(f)

#     texts = []
#     metadata = []

#     print("🧠 Preparing documents...")

#     for item in data:
#         combined_text = _record_text(item)
#         if not combined_text.strip():
#             continue

#         texts.append(combined_text)

#         full_content = item.get("content") or ""
#         metadata.append(
#             {
#                 "title": _record_title(item),
#                 "url": item.get("url") or "",
#                 "date": item.get("date"),
#                 "type": item.get("type") or "",
#                 "content": full_content[:500],
#             }
#         )

#     if not texts:
#         raise ValueError("No documents to index — check your JSON schema.")

#     print(f"🔢 Creating embeddings for {len(texts)} docs...")
#     embeddings = embed(texts)
#     embeddings = np.ascontiguousarray(np.asarray(embeddings, dtype=np.float32))

#     dim = embeddings.shape[1]

#     print("📦 Creating FAISS index...")
#     index = faiss.IndexFlatL2(dim)
#     index.add(embeddings)

#     os.makedirs(VECTOR_PATH, exist_ok=True)

#     faiss.write_index(index, f"{VECTOR_PATH}/index.faiss")

#     with open(f"{VECTOR_PATH}/metadata.json", "w", encoding="utf-8") as f:
#         json.dump(metadata, f, indent=2, ensure_ascii=False)

#     print("✅ Ingestion complete!")


# if __name__ == "__main__":
#     ingest()


import json
import os

import faiss
import numpy as np

from embeddings import embed

DATA_PATH = "data/flossk.json"
VECTOR_PATH = "vectorstore"


def _record_title(item: dict) -> str:
    if item.get("title"):
        return str(item["title"])
    if item.get("page"):
        return str(item["page"]).replace("-", " ").strip().title()
    return "Untitled"


def _header_lines(item: dict) -> list[str]:
    lines = []
    t = item.get("type")
    if t:
        lines.append(f"Type: {t}")
    d = item.get("date")
    if d not in (None, "", "null"):
        lines.append(f"Date: {d}")
    return lines


def _record_text(item: dict) -> str:
    title = _record_title(item)
    body = (item.get("content") or "").strip()
    header = _header_lines(item)
    prefix = "\n".join(header)
    if prefix and body:
        return f"{title}\n{prefix}\n\n{body}"
    if prefix and not body:
        return f"{title}\n{prefix}"
    if body:
        return f"{title}\n\n{body}"
    return title


def ingest():
    print("📥 Loading dataset...")

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    texts = []
    metadata = []

    print("🧠 Preparing documents...")

    for item in data:
        combined_text = _record_text(item)
        if not combined_text.strip():
            continue

        texts.append(combined_text)

        full_content = item.get("content") or ""
        metadata.append(
            {
                "title": _record_title(item),
                "url": item.get("url") or "",
                "date": item.get("date"),
                "type": item.get("type") or "",
                "content": full_content[:500],
            }
        )

    if not texts:
        raise ValueError("No documents to index — check your JSON schema.")

    print(f"🔢 Creating embeddings for {len(texts)} docs...")

    print(texts)
    embeddings = embed(texts)
    embeddings = np.ascontiguousarray(np.asarray(embeddings, dtype=np.float32))

    dim = embeddings.shape[1]

    print("📦 Creating FAISS index...")
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    os.makedirs(VECTOR_PATH, exist_ok=True)

    faiss.write_index(index, f"{VECTOR_PATH}/index.faiss")

    with open(f"{VECTOR_PATH}/metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print("✅ Ingestion complete!")


if __name__ == "__main__":
    ingest()