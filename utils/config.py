import os
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings

load_dotenv()

def get_Settings():
    AOAI_ENDPOINT = os.getenv("AOAI_ENDPOINT", "")
    AOAI_API_KEY = os.getenv("AOAI_API_KEY", "")
    AOAI_API_VERSION = os.getenv("AOAI_API_VERSION", "2024-10-21")
    DEPLOY_CHAT = os.getenv("AOAI_DEPLOY_GPT4O_MINI", "gpt-4o-mini")
    DEPLOY_EMBED = (
        os.getenv("AOAI_DEPLOY_EMBED_3_SMALL")
        or os.getenv("AOAI_DEPLOY_EMBED_3_LARGE")
        or os.getenv("AOAI_DEPLOY_EMBED_ADA")
    )

    if not (AOAI_ENDPOINT and AOAI_API_KEY and DEPLOY_CHAT and DEPLOY_EMBED):
        raise ValueError("환경변수(.env) 검증 실패: AOAI_ENDPOINT / AOAI_API_KEY / 배포명 확인 필요")

    llm = AzureChatOpenAI(
        azure_endpoint=AOAI_ENDPOINT,
        api_version=AOAI_API_VERSION,
        azure_deployment=DEPLOY_CHAT,
        api_key=AOAI_API_KEY,
        temperature=0.2,
    )

    emb = AzureOpenAIEmbeddings(
        azure_endpoint=AOAI_ENDPOINT,
        api_version=AOAI_API_VERSION,
        azure_deployment=DEPLOY_EMBED,
        api_key=AOAI_API_KEY,
    )

    return llm, emb

__all__ = ["get_Settings"]
