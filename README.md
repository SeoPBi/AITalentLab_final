이 프로젝트는 LangGraph + RAG 기반 리뷰 분석 및 요약 시스템입니다.
사용자가 Streamlit 웹 인터페이스에서 질문을 입력하면, LangGraph 파이프라인이 동작하여
벡터 검색 → RAG 요약 → 에이전트 분석 단계를 거쳐 결과를 반환합니다.

🎯 주요 목표
# 리뷰 데이터에 대한 요약 정보 제공 #
RAG (Retrieval-Augmented Generation) 구조로 문맥 기반 답변 생성
LangGraph로 RAG, Agent, Search 모듈을 시각적으로 관리
Streamlit UI에서 대화형 검색 및 히스토리 관리

🧩 실행 방법
1. /sample/test.csv 파일 업로드
2. 상품선택
3. 질문입력 ex)리뷰 요약해줘

💾 검색기록 초기화는 다음 질문을 하게되면 이전 검색기록이 나와 초기화가능