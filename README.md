👉 기획배경 
최근 이사준비 중 전자기기, 가구 등등 필요한 물품을 구입할려고 후기들을 
많이 보게되었는데 후기를 종합하여 간략히 볼수 있는 사이트가 있으면 좋겠다
생각하여 기획하게 되었습니다.

🧠 LangGraph + RAG 기반 리뷰 분석 및 요약 시스템
이 프로젝트는 LangGraph + RAG 기반 리뷰 분석 및 요약 시스템입니다.
사용자가 Streamlit 웹 인터페이스에서 질문을 입력하면,
LangGraph 파이프라인이 동작하여 벡터 검색 → RAG 요약 → 에이전트 분석 단계를 거쳐 결과를 반환합니다.

🎯 주요 목표
# 리뷰 데이터에 대한 요약 정보 제공 
# 별점 단위로 리뷰 보기 기능 제공
# 핵심 지표: 리뷰 수, 평균 평점

RAG (Retrieval-Augmented Generation) 구조를 활용한 문맥 기반 답변 생성
LangGraph를 통한 RAG, Agent, Search 모듈의 시각적 관리
Streamlit UI에서 대화형 검색 및 히스토리 관리 기능 지원

🧩 실행 방법
1. test.csv 파일 업로드
2. 상품 선택
3. 질문 입력 (예: 리뷰 요약해줘)

💾 검색 기록 초기화 방법
새로운 질문을 입력하면 이전 검색 기록이 화면에 표시됩니다.
다음 질문을 입력할 때, 기존 검색 기록이 자동으로 갱신되어 초기화 효과를 가집니다.

⚙️ 기술 스택
언어	Python 
프레임워크	Streamlit, LangChain, LangGraph
모델	OpenAI GPT (gpt-4o, gpt-4o-mini 등)
벡터DB	FAISS
데이터	CSV 기반 리뷰 데이터