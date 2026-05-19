---
name: ncs-module-parsing
description: NCS 학습모듈 PDF(LM2001020231_23v5 프로그래밍 언어 활용, 113p)를 pdfplumber로 텍스트 추출하고, 섹션(능력단위 요소·수행준거·학습내용·예제코드·평가준거 등)을 분류하여 1500토큰 청크로 분할한 JSON을 생성한다. 인덱싱 전처리 단계에서 1회 실행. PDF 갱신 시 재실행.
---

# ncs-module-parsing

## 목적
NCS 학습모듈 PDF → 구조화된 JSON(섹션 라벨 + 페이지 + 청크). RAG 인덱싱을 위한 원천 데이터 생성.

## 입력
- PDF 경로 (예: `LM2001020231_23v5.pdf`, 113p)
- 출력 경로 (예: `_workspace/ncs/ncs_module.json`)

## 처리 순서

### 1) 텍스트 추출 (pdfplumber)
```python
import pdfplumber
def extract_pages(pdf_path: str) -> list[dict]:
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            pages.append({"page": i, "text": text})
    return pages
```

### 2) 섹션 분류
NCS 학습모듈 표준 섹션 키워드로 라벨링:

| 섹션 라벨 | 키워드 패턴 |
|----------|------------|
| `cover` | 학습모듈명·수준·시간 (1~3p) |
| `outline` | 학습 개요·학습 흐름도 |
| `unit_element` | "능력단위요소", "수행준거" |
| `learning_content` | "학습내용", "학습 1", "학습 2", "학습 3" |
| `example_code` | 코드 블록(들여쓰기·"```·예제"·식별자 패턴) |
| `assessment` | "평가준거", "평가방법", "평가 도구" |
| `reference` | "참고자료", "용어정의" |

분류 규칙:
- 페이지 단위로 우선 라벨 → 동일 페이지 내 다중 섹션이면 줄 단위로 재분류
- 예제 코드는 별도 추출 (들여쓰기 4 이상 또는 ``` 블록)

### 3) 1500토큰 청킹
```python
def chunk_by_tokens(text: str, target_tokens: int = 1500, overlap: int = 150) -> list[str]:
    # tiktoken(cl100k_base) 또는 한국어 근사: 1토큰 ≈ 2.5자
    # 청크 경계는 문단 단위(빈 줄) 우선, 부족 시 문장 단위
    ...
```

## 출력 JSON 스키마
```json
{
  "module_id": "LM2001020231_23v5",
  "module_title": "프로그래밍 언어 활용",
  "level": 5,
  "total_pages": 113,
  "chunks": [
    {
      "chunk_id": "C0001",
      "section": "unit_element",
      "learning_unit": "학습1",
      "pages": [47, 48],
      "tokens": 1480,
      "text": "..."
    }
  ]
}
```

## 품질 체크
- 예제 코드 청크는 `code_language` 필드 추가 (python/java/c/cpp/js)
- 청크당 토큰 1300~1700 범위
- 페이지 누락 없음 (1~113 모두 커버)
- 학습 1·2·3 청크가 각각 최소 5개 이상

## 재실행 시점
- PDF 원본 교체
- 섹션 분류 규칙 변경
- 청크 토큰 크기 정책 변경
