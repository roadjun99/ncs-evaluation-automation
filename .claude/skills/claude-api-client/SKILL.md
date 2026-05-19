---
name: claude-api-client
description: anthropic SDK(Python)로 평가 문항·분석 산출물을 생성하는 표준 호출 패턴을 제공한다. JSON 강제(stop_sequences, tool_use 우회 패턴), 시스템 프롬프트 캐싱, 재시도(429/529), 토큰 예산을 표준화. 모든 Producer 에이전트가 외부 LLM 호출 시 이 패턴을 따른다.
---

# claude-api-client

## 표준 호출 함수

```python
import os, json, time
from anthropic import Anthropic
from anthropic._exceptions import APIStatusError, RateLimitError, APIConnectionError

client = Anthropic()  # ANTHROPIC_API_KEY 환경변수

MODEL = "claude-opus-4-7"  # CLAUDE.md 공통 원칙
MAX_TOKENS = 8192

def call_claude(system: str, user: str, *,
                model: str = MODEL,
                max_tokens: int = MAX_TOKENS,
                cache_system: bool = True,
                json_mode: bool = True,
                max_retries: int = 3) -> str:
    system_blocks = [{"type": "text", "text": system}]
    if cache_system:
        system_blocks[0]["cache_control"] = {"type": "ephemeral"}

    for attempt in range(max_retries):
        try:
            resp = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                system=system_blocks,
                messages=[{"role": "user", "content": user}],
                stop_sequences=["\n\n---END---"] if json_mode else None,
            )
            return resp.content[0].text
        except (RateLimitError, APIConnectionError) as e:
            wait = 2 ** attempt
            time.sleep(wait)
        except APIStatusError as e:
            if e.status_code in (429, 529):
                time.sleep(2 ** attempt)
            else:
                raise
    raise RuntimeError(f"max_retries({max_retries}) exceeded")
```

## JSON 강제 패턴

### 패턴 A — 시스템 프롬프트 강제
```text
[STRICT]
- JSON/JSONL 외 모든 출력(설명·markdown 코드펜스·인사말) 금지.
- 첫 글자는 `{` 또는 `[`로 시작.
- 출력 종료 시 `\n\n---END---` 추가.
```

### 패턴 B — JSONL 파싱
```python
def parse_jsonl(raw: str) -> list[dict]:
    items = []
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line or line.startswith("```"):
            continue
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return items
```

### 패턴 C — 검증 실패 시 자체 재호출
```python
from pydantic import ValidationError

def call_with_schema(system: str, user: str, schema_cls, max_attempts: int = 2):
    last_errors = ""
    for i in range(max_attempts):
        raw = call_claude(system + last_errors, user)
        items = parse_jsonl(raw)
        errs = []
        for j, it in enumerate(items):
            try: schema_cls.model_validate(it)
            except ValidationError as e: errs.append(f"#{j}: {e}")
        if not errs:
            return items
        last_errors = f"\n\n[PREVIOUS_ERRORS]\n" + "\n".join(errs[:5])
    raise ValueError(f"schema validation failed after {max_attempts} attempts")
```

## 프롬프트 캐싱 정책
- `system` 블록: 항상 캐싱 (`cache_control: ephemeral`)
- 시스템 프롬프트가 1024 토큰 이상일 때만 캐시 효과 — `prompt-templates`의 공통 헤더 + 스킬 참조 텍스트를 함께 묶어 토큰 임계를 넘김
- 5분 TTL: 연속 호출 시 cache hit 기대

## 토큰 예산

| 작업 | max_tokens | 비고 |
|------|-----------|------|
| CL · SS (단순) | 4096 | 문항당 ~200토큰 × 20 |
| WE-SBJ · WE-OBJ | 6144 | 코드 블록 포함 |
| PF | 4096 | dimension 7개 × 600토큰 |
| 통계 보고서 | 8192 | 표·해석 포함 |
| 시각화 HTML | 8192 | 인라인 CSS/JS |

## 실패 처리
- 3회 재시도 후 실패: `_workspace/h{1,2}/errors/{timestamp}_{role}.log`에 system+user+예외 기록
- 오케스트레이터에 `verdict: error` 보고 → Human Gate 발동
