from __future__ import annotations
from typing import List, Dict, Any
import streamlit as st
from langchain_community.vectorstores import FAISS
from langchain_openai import AzureOpenAIEmbeddings

@st.cache_resource
def build_vector_store(
    texts: List[str],
    metas: List[Dict[str, Any]],
    _emb: AzureOpenAIEmbeddings,   
    emb_key: str = "default",      
) -> FAISS:
    return FAISS.from_texts(texts, _emb, metadatas=metas)

def get_retriever(vs: FAISS, k: int = 5):
    return vs.as_retriever(search_kwargs={"k": k})
