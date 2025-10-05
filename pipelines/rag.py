from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

def build_rag_chain(retriever, llm):
    prompt = ChatPromptTemplate.from_template(
        """
너는 '제품 리뷰 분석 컨설턴트'다.

형식:
- 요약 (두 문장 이내)
- 장점 Top 3
- 단점 Top 3
- 실제 리뷰 (제품명 포함 원문 2~3개, 한 줄씩)

[질문]
{question}

[검색 결과]
{context}
""".strip()
    )

    def _format_docs(docs):
        return "\n\n".join([d.page_content[:800] for d in docs])

    chain = (
        {
            "context": retriever | _format_docs,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
    )
    return chain

def run_rag(chain, query: str) -> str:
    return chain.invoke(query).content
