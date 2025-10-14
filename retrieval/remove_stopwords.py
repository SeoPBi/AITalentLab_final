import re

# 불용어 제거 (한글 문장에서 불용어 제거 후 토큰화)
WORD = set(
    "그리고 그러나 그래서 또한 또는 이런 저런 등 너무 매우 정말 진짜 조금 약간 보통 거의 가장 함께 대한 입니다 에서 으로 는 은 이 가 을 를 도 만 까지 부터 에게".split()
)

def tokenize_korean(text: str):
    text = re.sub(r"[^0-9A-Za-z가-힣\s]", " ", str(text))
    return [t for t in text.split() if len(t) > 1 and t not in WORD]
