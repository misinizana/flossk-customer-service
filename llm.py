# import os

# import requests
# from dotenv import load_dotenv

# from prompts import system_prompt

# load_dotenv()

# OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
# OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
# DEFAULT_MODEL = "openai/gpt-oss-120b:free"


# def _format_context(context) -> str:
#     if isinstance(context, str):
#         return context
#     if not context:
#         return "(No matching pages were found in the knowledge base.)"
#     blocks = []
#     for i, doc in enumerate(context, start=1):
#         if not isinstance(doc, dict):
#             blocks.append(str(doc))
#             continue
#         title = doc.get("title") or "Untitled"
#         url = doc.get("url") or ""
#         body = doc.get("content") or ""
#         blocks.append(f"[{i}] {title}\nURL: {url}\n{body}")
#     return "\n\n---\n\n".join(blocks)


# def ask_llm(messages: list) -> str:
#     if not OPENROUTER_API_KEY:
#         raise RuntimeError(
#             "OPENROUTER_API_KEY is not set. Add it to your .env file."
#         )

#     res = requests.post(
#         OPENROUTER_URL,
#         headers={
#             "Authorization": f"Bearer {OPENROUTER_API_KEY}",
#             "Content-Type": "application/json",
#         },
#         json={
#             "model": os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
#             "messages": messages,
#             "temperature": 0.3,
#         },
#         timeout=120,
#     )
#     res.raise_for_status()
#     data = res.json()
#     try:
#         return data["choices"][0]["message"]["content"].strip()
#     except (KeyError, IndexError, TypeError) as e:
#         raise RuntimeError(f"Unexpected OpenRouter response: {data}") from e


# def generate_answer(messages: list, context) -> str:
#     context_str = _format_context(context)

#     user_parts = []
#     for m in messages:
#         if m.get("role") == "user":
#             user_parts.append(m.get("content", ""))
#     user_question = user_parts[-1] if user_parts else ""

#     rag_user_content = (
#         "Use the following excerpts from the FLOSSK website. "
#         "If the answer is not in the excerpts, say you do not have that information.\n\n"
#         f"CONTEXT:\n{context_str}\n\n"
#         f"QUESTION:\n{user_question}"
#     )

#     full_messages = [
#         {"role": "system", "content": system_prompt.strip()},
#         {"role": "user", "content": rag_user_content},
#     ]
#     return ask_llm(full_messages)


import os

import requests
from dotenv import load_dotenv

from prompts import system_prompt

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-120b:free"


def _format_context(context) -> str:
    if isinstance(context, str):
        return context
    if not context:
        return "(No matching pages were found in the knowledge base.)"
    blocks = []
    for i, doc in enumerate(context, start=1):
        if not isinstance(doc, dict):
            blocks.append(str(doc))
            continue
        title = doc.get("title") or "Untitled"
        url = doc.get("url") or ""
        dtype = doc.get("type") or ""
        date = doc.get("date")
        body = doc.get("content") or ""
        meta_lines = []
        if dtype:
            meta_lines.append(f"Type: {dtype}")
        if date not in (None, "", "null"):
            meta_lines.append(f"Date: {date}")
        meta = "\n".join(meta_lines)
        if meta:
            blocks.append(f"[{i}] {title}\n{meta}\nURL: {url}\n{body}")
        else:
            blocks.append(f"[{i}] {title}\nURL: {url}\n{body}")
    return "\n\n---\n\n".join(blocks)


def ask_llm(messages: list) -> str:
    if not OPENROUTER_API_KEY:
        raise RuntimeError(
            "OPENROUTER_API_KEY is not set. Add it to your .env file."
        )

    res = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL),
            "messages": messages,
            "temperature": float(os.getenv("LLM_TEMPERATURE", "0.45")),
        },
        timeout=120,
    )
    res.raise_for_status()
    data = res.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError) as e:
        raise RuntimeError(f"Unexpected OpenRouter response: {data}") from e


def generate_answer(messages: list, context) -> str:
    context_str = _format_context(context)

    user_parts = []
    for m in messages:
        if m.get("role") == "user":
            user_parts.append(m.get("content", ""))
    user_question = user_parts[-1] if user_parts else ""

    rag_user_content = (
        "Answer using ONLY the CONTEXT below (FLOSSK website excerpts). "
        "If the answer is not supported by the CONTEXT, say so plainly.\n\n"
        f"CONTEXT:\n{context_str}\n\n"
        f"USER MESSAGE:\n{user_question}"
    )

    full_messages = [
        {"role": "system", "content": system_prompt.strip()},
        {"role": "user", "content": rag_user_content},
    ]
    return ask_llm(full_messages)