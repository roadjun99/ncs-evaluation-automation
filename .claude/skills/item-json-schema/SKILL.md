---
name: item-json-schema
description: 평가 문항 5종(CL 체크리스트 / WE-SBJ 지필주관 / WE-OBJ 지필객관 / PF 포트폴리오 / SS 만족도)에 대한 pydantic 스키마와 ID 체계를 정의한다. Producer는 출력 스키마 검증, Reviewer는 입력 스키마 검증에 사용. 모든 문항 생성·검토 시 반드시 이 스키마를 준수.
---

# item-json-schema

## ID 체계

형식: `{TYPE}-L{N}-{SEQ}`

| TYPE | 평가 유형 | 예 |
|------|----------|----|
| CL | 체크리스트 | `CL-L1-001` |
| WE-SBJ | 지필주관식 | `WE-SBJ-L2-003` |
| WE-OBJ | 지필객관식 | `WE-OBJ-L2-005` |
| PF | 포트폴리오 | `PF-L3-001` |
| SS | 만족도 | `SS-001` (학습 단계 무관) |

- `N` ∈ {1, 2, 3} (학습 단계)
- `SEQ` 3자리 0패딩

## pydantic 스키마 (공통 베이스)

```python
from pydantic import BaseModel, Field
from typing import Literal

class ItemBase(BaseModel):
    item_id: str = Field(pattern=r"^(CL|WE-SBJ|WE-OBJ|PF|SS)-L[1-3]-\d{3}$|^SS-\d{3}$")
    learning_unit: Literal["학습1", "학습2", "학습3", "공통"]
    ncs_code: str = Field(pattern=r"^2001020231_23v5\.\d+(\.\d+)?$")
    difficulty: Literal["상", "중", "하"] | None = None
    source_pages: list[int] = []
```

## 유형별 스키마

### CL — 체크리스트
```python
class ChecklistItem(ItemBase):
    item_id: str = Field(pattern=r"^CL-L[1-3]-\d{3}$")
    category: Literal["설계서_기획_도출", "오류_식별_수정"]
    behavior_indicator: str  # 관찰 가능 동사로 시작
    criteria: dict[Literal["상", "중", "하"], str]
```

### WE-SBJ — 지필주관식 (코드 완성형)
```python
class WrittenSubjectiveItem(ItemBase):
    item_id: str = Field(pattern=r"^WE-SBJ-L[1-3]-\d{3}$")
    difficulty: Literal["상", "중", "하"]
    code_language: Literal["python", "java", "cpp", "c", "javascript"]
    stem_code: str               # 빈칸 ▢ 포함 원본 코드
    blanks: list[str]            # 정답 토큰 리스트(빈칸 순서대로)
    alt_answers: list[list[str]] = []  # 빈칸별 허용 대체답
    explanation: str
```

### WE-OBJ — 지필객관식 (4지선다)
```python
class WrittenObjectiveItem(ItemBase):
    item_id: str = Field(pattern=r"^WE-OBJ-L[1-3]-\d{3}$")
    difficulty: Literal["상", "중", "하"]
    stem: str
    choices: list[str] = Field(min_length=4, max_length=4)
    answer_index: int = Field(ge=0, le=3)
    distractor_rationale: list[str]  # 각 오답이 왜 매력적인가
    explanation: str
```

### PF — 포트폴리오 루브릭
```python
class PortfolioRubricItem(ItemBase):
    item_id: str = Field(pattern=r"^PF-L[1-3]-\d{3}$")
    dimension: str                # 평가 영역명 (예: 설계서 완성도)
    weight: float = Field(ge=0, le=1)
    criteria: dict[Literal["상", "중", "하"], str]
    evidence_required: list[str]  # 학습자가 제출해야 할 산출물
```

### SS — 만족도
```python
class SatisfactionItem(BaseModel):
    item_id: str = Field(pattern=r"^SS-\d{3}$")
    domain: Literal["수업진행방식", "수업난이도", "학습자소통", "피드백품질"]
    question_text: str
    scale: Literal["5점_Likert", "개방형"]
    reverse_coded: bool = False
```

## 일괄 검증 함수
```python
def validate_items(path: str, item_type: str) -> tuple[bool, list[str]]:
    model = {"CL": ChecklistItem, "WE-SBJ": WrittenSubjectiveItem,
             "WE-OBJ": WrittenObjectiveItem, "PF": PortfolioRubricItem,
             "SS": SatisfactionItem}[item_type]
    errors = []
    with open(path) as f:
        for i, line in enumerate(f):
            try: model.model_validate_json(line)
            except Exception as e: errors.append(f"L{i+1}: {e}")
    return len(errors) == 0, errors
```

## 출력 형식
- 단일 문항: JSON object
- 다수 문항: JSONL (한 줄에 하나)
- 사람용: Markdown 표 (Producer가 별도 변환)
