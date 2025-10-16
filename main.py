# ------------------------------------------------------
# 제품 리뷰 요약 분석기
# ------------------------------------------------------

import streamlit as st
from collections import Counter
from retrieval.remove_stopwords import WORD, tokenize_korean
from utils.config import get_Settings
from retrieval.vector_store import build_vector_store, get_retriever
from workflow.rag import build_rag_chain
from workflow.agent import build_agent
from workflow.graph import build_graph
from langchain.agents import Tool
from retrieval.search_service import calc_stats, top_keywords, search_reviews
from components.sidebar import render_sidebar, EN_TO_KO

st.set_page_config(page_title="리뷰 요약", page_icon="📝", layout="wide")
st.title("📝 제품 리뷰 정리")

#사이드바
df, view, pick, (smin, smax) = render_sidebar(show_history=True, history_input_key="query_text")

#핵심 지표
st.subheader("🔎 미리보기")
st.dataframe(view.rename(columns=EN_TO_KO).head(15), use_container_width=True)

st.subheader("📊 핵심 지표")
c1, c2 = st.columns(2)
c1.metric("리뷰 수", f"{len(view):,}")
c2.metric("평균 평점", f"{view['rating'].mean():.2f}" if len(view) else "-")

#LLM/emb 
try:
    llm, emb = get_Settings()
except ValueError as e:
    st.error(str(e))
    st.stop()

#RAG: FAISS 빌드
texts = view["review"].fillna("").astype(str).tolist()
metas  = [{"product": str(p)} for p in view["product"].fillna("").astype(str).tolist()]
if len(texts) == 0:
    st.warning("결과없음")
    st.stop()

vs = build_vector_store(texts, metas, emb)  
retriever = get_retriever(vs, k=5)

#검색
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

#LangGraph
graph_app = build_graph(
    llm=llm,
    rag_chain=rag_chain,
    agent_stats=agent_stats,
    agent_search=agent_search,
)

st.subheader("🧠 질문 입력")
q = st.text_input("질문을 입력하세요", key="query_text",
                  placeholder="예) 리뷰 요약해줘")

run_clicked = st.button("🔎 요약 실행", type="primary")
if run_clicked:
    st.session_state["allow_run"] = True

if st.session_state.get("allow_run") and q:
    with st.spinner("답변 준비 중…"):
        result = graph_app.invoke({"question": q})

    st.success("✅ 답변 완료")
    st.write(result["answer"])

    #히스토리 저장
    st.session_state.setdefault("search_history", [])
    st.session_state["search_history"].append({"question": q, "answer": result["answer"]})

    #결과를 세션에 저장해 rerun 후에도 유지
    st.session_state["last_q"] = q
    st.session_state["last_answer"] = result["answer"]

    st.session_state["allow_run"] = False

    #사이드바 즉시 반영을 위해 rerun
    st.rerun()

#rerun 이후에도 마지막 결과가 보이도록 렌더
if st.session_state.get("last_answer"):
    st.subheader("✅ 요약 결과")
    st.write(st.session_state["last_answer"])