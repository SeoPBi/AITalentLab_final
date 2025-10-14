from langchain_core.prompts import ChatPromptTemplate

FUSE_PROMPT = ChatPromptTemplate.from_template(
"""아래 두 결과를 읽고 하나의 최종 답변으로 깔끔하게 결합하라.
규칙:
- 먼저 핵심 요약 
- 필요하면 장점/단점 Bullet 3개 이내
- Agent와 RAG의 결과는 '실제 리뷰'를 요약하여 마지막에 기재

[RAG]
{rag}

[AGENT]
{agent}
""")

def fuse_with_llm(llm, rag_text: str, agent_text: str) -> str:
    return (FUSE_PROMPT | llm).invoke({"rag": rag_text, "agent": agent_text}).content
