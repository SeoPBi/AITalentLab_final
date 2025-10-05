# ------------------------------------------------------
# 제품 리뷰 요약 분석기
# ------------------------------------------------------

import os, pandas as pd, streamlit as st
from collections import Counter
from utils.text_utils import WORD, tokenize_korean
from utils.config import get_Settings
from retrieval.vector_store import build_vector_store, get_retriever
from pipelines.rag import build_rag_chain
from pipelines.agent import build_agent
from pipelines.graph import build_graph
from langchain.agents import Tool
from retrieval.search_service import calc_stats, top_keywords, search_reviews
from components.sidebar import render_sidebar

# ===== UI =====
st.set_page_config(page_title="리뷰 요약", page_icon="📝", layout="wide")
st.title("📝 제품 리뷰 정리")

# ===== 사이드바 =====
df, view, pick, (smin, smax) = render_sidebar(show_history=True, history_input_key="query_text")

# ===== 핵심 지표 =====
st.subheader("🔎 미리보기")
st.dataframe(view.head(15), use_container_width=True)

st.subheader("📊 핵심 지표")
c1, c2 = st.columns(2)
c1.metric("리뷰 수", f"{len(view):,}")
c2.metric("평균 평점", f"{view['rating'].mean():.2f}" if len(view) else "-")

# ===== LLM / emb =====
try:
    llm, emb = get_Settings()
except ValueError as e:
    st.error(str(e))
    st.stop()

# ===== RAG: FAISS 빌드 =====
texts = view["review"].fillna("").astype(str).tolist()
metas  = [{"product": str(p)} for p in view["product"].fillna("").astype(str).tolist()]
if len(texts) == 0:
    st.warning("RAG 빌드를 위해 필터 결과가 1건 이상 필요합니다.")
    st.stop()

vs = build_vector_store(texts, metas, emb)  
retriever = get_retriever(vs, k=5)

# ===== 검색 정의 =====
tools_stats = [
    Tool(name="calc_stats", func=lambda _: str(calc_stats(view)), description="현재 필터 통계"),
    Tool(name="top_keywords", func=lambda _: str(top_keywords(view, tokenize_korean, 10)), description="상위 키워드 10개"),
]
tools_search = [
    Tool(name="search_reviews", func=lambda q: search_reviews(retriever, q), description="질문 관련 리뷰 원문 검색"),
]

rag_chain = build_rag_chain(retriever, llm) 
agent_stats  = build_agent(llm, tools_stats,  memory=None)
agent_search = build_agent(llm, tools_search, memory=None)

# ===== LangGraph =====
graph_app = build_graph(
    llm=llm,
    rag_chain=rag_chain,
    agent_stats=agent_stats,
    agent_search=agent_search,
)

st.subheader("🧠 질문 입력")
q = st.text_input("질문을 입력하세요", placeholder="예시) 리뷰 요약해줘", key="query_text")

if "search_history" not in st.session_state:
    st.session_state["search_history"] = []

if q:
    with st.spinner("답변 준비 중…"):
        result = graph_app.invoke({"question": q})
    st.success("답변 완료")
    st.write(result["answer"])

    # 검색 기록 저장
    st.session_state["search_history"].append({
        "question": q,
        "answer": result["answer"]
    })
