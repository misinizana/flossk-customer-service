# from typing import Any, Optional

# from fastapi import FastAPI
# from pydantic import BaseModel

# from llm import generate_answer
# from rag import retrieve

# app = FastAPI(title="FLOSSK Customer Support API")


# class SourceItem(BaseModel):
#     title: str
#     url: str
#     text_preview: Optional[str] = None


# class ChatRequest(BaseModel):
#     message: str


# class ChatResponse(BaseModel):
#     response: str
#     context_used: str
#     sources: list[SourceItem] = []


# def _docs_to_context_string(docs: list[dict]) -> str:
#     parts = []
#     for d in docs:
#         title = d.get("title", "")
#         url = d.get("url", "")
#         content = d.get("content", "")
#         parts.append(f"## {title}\n{url}\n{content}")
#     return "\n\n".join(parts)


# def _docs_to_sources(docs: list[dict]) -> list[dict[str, Any]]:
#     out = []
#     for d in docs:
#         preview = (d.get("content") or "")[:280]
#         out.append(
#             {
#                 "title": d.get("title") or "Untitled",
#                 "url": d.get("url") or "",
#                 "text_preview": preview,
#             }
#         )
#     return out


# @app.post("/chat", response_model=ChatResponse)
# def chat(req: ChatRequest):
#     docs = retrieve(req.message)
#     context_str = _docs_to_context_string(docs)
#     sources = _docs_to_sources(docs)

#     answer = generate_answer(
#         messages=[{"role": "user", "content": req.message}],
#         context=docs,
#     )

#     return ChatResponse(
#         response=answer,
#         context_used=context_str,
#         sources=sources,
#     )


# @app.get("/health")
# def health():
#     return {"status": "ok"}


from datetime import datetime
from typing import Any, Optional

from fastapi import FastAPI
from pydantic import BaseModel

from llm import generate_answer
from rag import retrieve

app = FastAPI(title="FLOSSK Customer Support API")


class SourceItem(BaseModel):
    title: str
    url: str
    text_preview: Optional[str] = None


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    context_used: str
    sources: list[SourceItem] = []


def _parse_listed_date(raw: object) -> Optional[datetime]:
    if not raw or not isinstance(raw, str):
        return None
    s = raw.strip()
    for fmt in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


# def _temporal_question(q: str) -> bool:
#     q = q.lower()
#     keys = (
#         "latest",
#         "newest",
#         "most recent",
#         "last event",
#         "next event",
#         "upcoming",
#         "soonest",
#         "nearest",
#     )
#     return any(k in q for k in keys)


# def _prioritize_temporal(question: str, docs: list[dict]) -> list[dict]:
#     if not docs or not _temporal_question(question):
#         return docs

#     events = [d for d in docs if str(d.get("type") or "").lower() == "event"]
#     if len(events) < 2:
#         return docs

#     dated = []
#     undated = []
#     for d in events:
#         dt = _parse_listed_date(d.get("date"))
#         if dt is not None:
#             dated.append((dt, d))
#         else:
#             undated.append(d)

#     if not dated:
#         return docs

#     dated.sort(key=lambda x: x[0], reverse=True)
#     ordered_events = [d for _, d in dated] + undated
#     others = [d for d in docs if d not in events]
#     return ordered_events + others


def _docs_to_context_string(docs: list[dict]) -> str:
    parts = []
    for d in docs:
        title = d.get("title", "")
        url = d.get("url", "")
        dtype = d.get("type", "")
        date = d.get("date")
        content = d.get("content", "")
        head = f"## {title}\nURL: {url}"
        if dtype:
            head += f"\nType: {dtype}"
        if date not in (None, "", "null"):
            head += f"\nDate: {date}"
        parts.append(f"{head}\n{content}")
    return "\n\n".join(parts)


def _docs_to_sources(docs: list[dict]) -> list[dict[str, Any]]:
    out = []
    for d in docs:
        preview = (d.get("content") or "")[:280]
        out.append(
            {
                "title": d.get("title") or "Untitled",
                "url": d.get("url") or "",
                "text_preview": preview,
            }
        )
    return out


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    docs = retrieve(req.message)
    # docs = _prioritize_temporal(req.message, docs)
    context_str = _docs_to_context_string(docs)
    sources = _docs_to_sources(docs)

    answer = generate_answer(
        messages=[{"role": "user", "content": req.message}],
        context=docs,
    )

    return ChatResponse(
        response=answer,
        context_used=context_str,
        sources=sources,
    )


@app.get("/health")
def health():
    return {"status": "ok"}