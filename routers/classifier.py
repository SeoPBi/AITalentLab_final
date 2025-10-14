import re

RAG_HINTS   = ["원문", "리뷰 원문", "출처", "인용"]
AGENT_HINTS = ["검색", "찾아"]

def score_query(q: str) -> tuple[int, int]:
    text = q.lower()
    rag = sum(1 for k in RAG_HINTS   if k.lower() in text)
    ag  = sum(1 for k in AGENT_HINTS if k.lower() in text)
    if re.search(r"\btop\s*\d+\b", text) or re.search(r"상위\s*\d+", text):
        rag += 1; ag += 1
    return rag, ag

def apply_prefix(q: str):
    t = q.strip()
    if t.lower().startswith("@rag"):
        return "rag", t[4:].strip()
    if t.lower().startswith("@agent"):
        return "agent", t[6:].strip()
    return None, t
