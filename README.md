# 리뷰 분석·요약 AI Agent (LangGraph + RAG)

리뷰 CSV를 올리고 질문하면 **요약, 장점·단점, 통계, 실제 리뷰 근거**를 한 번에 보여주는 시스템입니다.
SK AX AI 부트캠프 최종과제로 만들었습니다.

![실행 화면](review_screenshot.png)

## 1. 기획 배경

이사를 준비하면서 전자기기와 가구 후기를 많이 찾아봤는데, 후기가 많을수록 다 읽기 어렵고 장단점을 정리하기도 힘들었습니다.
여러 후기를 종합해 짧게 볼 수 있는 도구가 있으면 좋겠다고 생각해 기획했습니다.

## 2. 주요 기능

- CSV 업로드 후 상품과 평점 범위로 필터링
- 리뷰 수, 평균 평점 등 핵심 지표 표시
- 질문을 입력하면 요약, 장점 Top3, 단점 Top3, 실제 리뷰 근거를 함께 답변
- 이전 질문과 답변을 검색 기록으로 다시 보기, 초기화 버튼 제공

## 3. 동작 구조

```
CSV 업로드 → 컬럼 정리·필터 → FAISS 벡터 저장소
                                   │
     ┌─────────────────────────────┘
     ▼
 [RAG] → [AGENT_STATS] → [AGENT_SEARCH] → [FUSE] → 최종 답변
```

| 노드 | 하는 일 |
|---|---|
| RAG | 질문과 관련된 리뷰를 찾아 요약, 장점·단점 Top3, 실제 리뷰를 생성 |
| AGENT_STATS | 통계 도구(리뷰 수, 평균 평점, 긍정·부정 비율)와 키워드 Top10 도구를 호출 |
| AGENT_SEARCH | 질문과 관련된 리뷰 원문을 제품명과 함께 검색 |
| FUSE | 세 결과를 LLM으로 하나의 답변으로 합침 |

**구조를 이렇게 정한 이유**

- **RAG로 요약:** 업로드한 리뷰 안에서만 근거를 찾게 해서, LLM이 없는 내용을 지어내지 않도록 했습니다.
- **숫자는 도구로 계산:** 평균 평점이나 비율을 LLM에 맡기면 틀릴 수 있어서, pandas로 계산하는 함수를 도구(Tool)로 만들어 Agent가 호출하게 했습니다.
- **원문 검색 분리:** 요약만으로는 믿기 어려워서 실제 리뷰 원문을 근거로 보여주는 Agent를 따로 뒀습니다.
- **입력 데이터 처리:** CSV 컬럼명이 한글이든 영문이든 자동으로 맞추고, 같은 데이터로 벡터 저장소를 다시 만들지 않도록 Streamlit 캐시를 사용했습니다.

## 4. 기술 스택

| 구분 | 사용 기술 |
|---|---|
| 언어 | Python |
| LLM 오케스트레이션 | LangGraph, LangChain |
| LLM, 임베딩 | Azure OpenAI (gpt-4o-mini, text-embedding-3-small) |
| 벡터 저장소 | FAISS |
| 화면 | Streamlit |
| 데이터 처리 | pandas |

## 5. 폴더 구조

```
├─ main.py              # Streamlit 화면, 전체 흐름 연결
├─ components/          # 사이드바 (CSV 업로드, 필터, 검색 기록)
├─ retrieval/           # 벡터 저장소, 통계·키워드·원문 검색 함수
├─ workflow/            # LangGraph 그래프, RAG 체인, Agent
├─ routers/             # 결과 결합(FUSE), 질문 분류
├─ utils/config.py      # 환경변수 로드, LLM·임베딩 설정
└─ sample/test.csv      # 테스트용 샘플 데이터 (5개 제품, 리뷰 20건)
```

## 6. 실행 방법

**1) 패키지 설치**

```bash
pip install -r requirements.txt
```

**2) 환경변수 설정**

프로젝트 최상위에 `.env` 파일을 만들고 Azure OpenAI 정보를 입력합니다.

```
AOAI_ENDPOINT=https://<your-resource>.openai.azure.com/
AOAI_API_KEY=<your-api-key>
AOAI_API_VERSION=2024-10-21
AOAI_DEPLOY_GPT4O_MINI=<chat-deployment-name>
AOAI_DEPLOY_EMBED_3_SMALL=<embedding-deployment-name>
```

**3) 실행**

```bash
streamlit run main.py
```

**4) 사용**

1. 왼쪽 사이드바에서 `sample/test.csv` 업로드
2. 상품과 평점 범위 선택
3. 질문 입력 (예: `리뷰 요약해줘`)

CSV는 `제품, 별점, 리뷰내용, 등록일` 또는 `product, rating, review, date` 컬럼이 필요합니다.

## 7. 한계와 개선 방향

- **질문과 상관없이 모든 노드가 실행됩니다.** 질문 하나에 LLM을 네 번 이상 호출해서 응답이 느리고 비용이 듭니다.
  → 질문 분류 코드(`routers/classifier.py`)를 만들어 두었고, 이를 LangGraph 조건 분기로 연결해 필요한 노드만 실행하도록 바꿀 계획입니다.
- **"(전체)" 상품으로 질문하면 서로 다른 제품의 리뷰가 하나의 요약으로 섞입니다.**
  → 제품별로 나눠 요약한 뒤 합치는 방식으로 개선할 계획입니다.
