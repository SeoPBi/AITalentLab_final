import pandas as pd
import streamlit as st

EN_TO_KO = {"product": "제품", "rating": "별점", "review": "리뷰내용", "date": "등록일"}
KO_TO_EN = {v: k for k, v in EN_TO_KO.items()}
REQ_EN = set(EN_TO_KO.keys())
REQ_KO = set(EN_TO_KO.values())

def _invalidate_run():
    st.session_state["allow_run"] = False
    st.session_state.pop("last_answer", None)
    st.session_state.pop("last_q", None)
    if "query_text" in st.session_state:
            st.session_state["query_text"] = ""
            
def _normalize_and_prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]
    cols = set(df.columns); cols_lower = {c.lower() for c in df.columns}
    if REQ_EN.issubset(cols_lower):
        df.columns = [c.lower() for c in df.columns]
    elif REQ_KO.issubset(cols):
        df.rename(columns=KO_TO_EN, inplace=True)
    else:
        st.error("필수 컬럼 누락")
        st.stop()

    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["review"] = df["review"].astype(str)
    df = df.dropna(subset=["rating", "review"])
    return df

def _filter_view(df: pd.DataFrame):
    prods = ["(전체)"] + sorted(df["product"].astype(str).unique().tolist())
    with st.sidebar:
        pick = st.selectbox("상품 선택", prods, key="sb_product", on_change=_invalidate_run)
        rmin, rmax = int(df["rating"].min()), int(df["rating"].max())
        smin, smax = st.slider("평점 범위", rmin, rmax, (rmin, rmax),
                               key="sb_rating", on_change=_invalidate_run)

    mask = (df["rating"] >= smin) & (df["rating"] <= smax)
    if pick != "(전체)":
        mask &= (df["product"].astype(str) == pick)
    return df[mask].copy(), pick, (smin, smax)

def _history_panel(max_items: int = 30, input_key: str = "query_text"):
    st.sidebar.subheader("🔎 검색 기록")
    st.session_state.setdefault("search_history", [])
    col_a, _ = st.sidebar.columns([1, 2])
    if col_a.button("초기화", use_container_width=True):
        st.session_state["search_history"].clear()
        st.session_state["allow_run"] = False  
        if input_key in st.session_state:
            st.session_state[input_key] = ""
        st.rerun()

    hist = st.session_state["search_history"]
    if not hist:
        st.sidebar.info("아직 검색 기록이 없습니다.")
        return

    for i, item in enumerate(reversed(hist[-max_items:]), 1):
        q = item.get("question", ""); a = item.get("answer", "")
        with st.sidebar.expander(f"{i}. {q[:30]}{'…' if len(q) > 30 else ''}"):
            st.markdown(f"**질문:** {q}")
            st.markdown(f"**답변:** {a[:200]}{'…' if len(a) > 200 else ''}")

def render_sidebar(show_history: bool = True, history_input_key: str = "query_text"):
    st.sidebar.header("📥 데이터")
    st.session_state.setdefault("allow_run", False)  
    up = st.sidebar.file_uploader("CSV 업로드 (sample/test.csv업로드)", type=["csv"])
    if not up:
        st.info("샘플 CSV가 있으면 업로드해 주세요.")
        st.stop()

    df = _normalize_and_prepare(pd.read_csv(up))
    view, pick, rng = _filter_view(df)

    if show_history:
        _history_panel(input_key=history_input_key)

    return df, view, pick, rng
