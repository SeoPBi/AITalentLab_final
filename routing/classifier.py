import re

RAG_HINTS   = ["근거", "인용", "요약", "장점", "단점", "top", "보고서", "정리", "리포트"]
AGENT_HINTS = ["키워드", "통계", "비율", "상위", "찾아", "검색", "필터", "계산", "표"]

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
