from collections import Counter
from typing import List, Dict, Any, Callable

def calc_stats(view_df) -> Dict[str, Any]:
    if len(view_df) == 0:
        return {"count": 0, "avg_rating": 0.0, "pos_rate": 0.0, "neg_rate": 0.0}
    return {
        "count": int(len(view_df)),
        "avg_rating": round(float(view_df["rating"].mean()), 2),
        "pos_rate": round(float((view_df["rating"] >= 4).mean() * 100), 1),
        "neg_rate": round(float((view_df["rating"] <= 2).mean() * 100), 1),
    }

def top_keywords(view_df, tokenize_korean: Callable[[str], List[str]], n: int = 10):
    tokens = []
    for r in view_df["review"].astype(str):
        tokens += tokenize_korean(r)
    return Counter(tokens).most_common(n)

def search_reviews(retriever, q: str):
    docs = retriever.get_relevant_documents(q)
    return "\n".join([f"({d.metadata.get('product', '')}) {d.page_content}" for d in docs])
