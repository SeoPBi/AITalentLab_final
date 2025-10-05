import pandas as pd
import streamlit as st

REQUIRED_COLUMNS = {"product", "rating", "review", "date"}

def _validate_and_prepare_df(df: pd.DataFrame) -> pd.DataFrame:
    lowered = {c.lower() for c in df.columns}
    missing = REQUIRED_COLUMNS - lowered
    if missing:
        st.error(f"필수 컬럼 누락: {REQUIRED_COLUMNS} (현재: {sorted(df.columns)})")
        st.stop()

    df = df.copy()
    df.columns = [c.lower() for c in df.columns]
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["review"] = df["review"].astype(str)
    df = df.dropna(subset=["rating", "review"])
    return df

def _apply_filters(df: pd.DataFrame):
    prods = ["(전체)"] + sorted(df["product"].astype(str).unique().tolist())
    with st.sidebar:
        pick = st.selectbox("상품 선택", prods)
        rmin, rmax = int(df["rating"].min()), int(df["rating"].max())
        smin, smax = st.slider("평점 범위", rmin, rmax, (rmin, rmax))

    mask = (df["rating"] >= smin) & (df["rating"] <= smax)
    if pick != "(전체)":
        mask &= (df["product"].astype(str) == pick)
    view = df[mask].copy()
    return view, pick, (smin, smax)

def _render_history(max_items: int = 30, input_key: str = "query_text"):
    st.sidebar.subheader("🔎 검색 기록")
    st.session_state.setdefault("search_history", [])  

    col_a, col_b = st.sidebar.columns([1, 2])
    with col_a:
        if st.button("초기화", use_container_width=True):
            st.session_state["search_history"] = []
            # 메인 입력창도 비워서 자동 실행 방지
            if input_key in st.session_state:
                st.session_state[input_key] = ""
            st.rerun()

    hist = st.session_state["search_history"]
    if not hist:
        st.sidebar.info("아직 검색 기록이 없습니다.")
        return

    for i, item in enumerate(reversed(hist[-max_items:]), 1):
        q = item.get("question", "")
        a = item.get("answer", "")
        with st.sidebar.expander(f"{i}. {q[:30]}{'…' if len(q) > 30 else ''}"):
            st.markdown(f"**질문:** {q}")
            st.markdown(f"**답변:** {a[:200]}{'…' if len(a) > 200 else ''}")

def render_sidebar(show_history: bool = True, history_input_key: str = "query_text"):
    st.sidebar.header("📥 데이터")
    uploader = st.sidebar.file_uploader(
        "CSV 업로드 (testFile.csv업로드)", type=["csv"]
    )
    if not uploader:
        st.info("샘플 CSV가 있으면 업로드해 주세요.")
        st.stop()

    df = pd.read_csv(uploader)
    df = _validate_and_prepare_df(df)
    view, pick, rng = _apply_filters(df)

    if show_history:
        _render_history(input_key=history_input_key)

    return df, view, pick, rng
