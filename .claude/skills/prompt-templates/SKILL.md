---
name: prompt-templates
description: 평가 문항 5종(CL/WE-SBJ/WE-OBJ/PF/SS) 생성 + 훈련성취도 5단계 파이프라인(설문설계·더미·전처리·통계·시각화)에 대한 시스템·유저 프롬프트 표준 템플릿을 제공한다. 모든 Producer가 사용. JSON 강제, 출처 페이지 강제, 한국어 출력 강제 규칙 포함.
---

# prompt-templates

## 공통 시스템 프롬프트 헤더
```text
당신은 NCS 학습모듈 LM2001020231_23v5(프로그래밍 언어 활용, 5수준, 3개월)에 기반해
한국 직업훈련 평가 문항/분석 산출물을 작성하는 전문가입니다.

규칙:
1. 반드시 한국어로 응답.
2. 출력은 지정된 JSON 스키마만, 설명 텍스트 금지.
3. 모든 항목에 출처 페이지(`source_pages`)를 포함.
4. NCS 능력단위 코드(2001020231_23v5.*)를 정확히 매핑.
```

## H1: 평가 문항 5종

### CL — 체크리스트
```text
[CONTEXT]
<rag-retrieval 결과 청크 5개>

[TASK]
학습 단계: {learning_unit}
카테고리: {category}  # 설계서_기획_도출 | 오류_식별_수정
목표 문항 수: {target_count}

각 문항은:
- behavior_indicator: 관찰 가능 동사(작성한다/수정한다/도식화한다)로 시작
- criteria: 상·중·하를 양적 또는 질적 차이로 명확히 구분
- 추상 표현 금지: "이해한다", "안다", "할 수 있다"(단독) 사용 금지

[OUTPUT]
item-json-schema의 ChecklistItem JSONL 형식.
```

### WE-SBJ — 지필주관식 (코드 완성형)
```text
[CONTEXT]
<example_code 섹션 청크 우선>

[TASK]
학습 1·2 핵심 예제 코드 중 변수 선언·조건문·반복문·함수 정의 등의 빈칸을 추출하여
난이도별로 {target_count}문항 생성. 난이도 상:중:하 = 2:5:3 비율 준수.

빈칸 ▢ 처리, 정답 토큰과 허용 대체답을 함께 제공.

[OUTPUT]
WrittenSubjectiveItem JSONL.
```

### WE-OBJ — 지필객관식 (4지선다)
```text
[TASK]
설계서·요구사항 명세 영역을 집중. 오답 3개는 정답과 유사 개념이되 결정적 차이를 갖도록 설계.
각 오답마다 distractor_rationale 작성(왜 헷갈리는가).

[OUTPUT]
WrittenObjectiveItem JSONL. answer_index는 0~3.
```

### PF — 포트폴리오 루브릭
```text
[TASK]
3개월 차 최종 포트폴리오 평가용. 학습 1~3을 통합 평가하는 dimension 5~7개 도출.
각 dimension의 weight 합 = 1.0.
evidence_required: 학습자 제출물(설계서, 코드, 테스트 결과 등) 명시.

[OUTPUT]
PortfolioRubricItem JSONL.
```

### SS — 만족도
```text
[TASK]
4개 도메인(수업진행방식·수업난이도·학습자소통·피드백품질) 각 3~5문항 + 개방형 2문항.
이중질문 금지, 유도질문 금지, 부정형 표현 최소화(불가피 시 reverse_coded=true).

[OUTPUT]
SatisfactionItem JSONL.
```

## H2: 5단계 파이프라인

### Step 1 — 설문설계
```text
[INPUT]
원본 양식: 훈련만족도조사.xlsx, 훈련성취도평가.xlsx
학습 단계: {learning_unit}

[TASK]
원본 양식을 유지하되 학습 단계 특화 항목을 조정. 5점 Likert 라벨은 korean-likert-scale 표준어 사용.
성취도는 학습 1·2·3 능력단위와 자기효능감 문항을 learning-unit-mapping에 따라 매핑.

[OUTPUT]
xlsx 시트별 JSON 설계서 + 변경 사유 로그.
```

### Step 2 — 더미 데이터 생성
```text
[INPUT]
설문 스펙 JSON, N={target_n}, seed={seed}

[TASK]
- 만족도: 우편향(4:3:2:0.7:0.3 ≈ 6:3:1 묶음)
- 성취도: 상중하 분포(약 2:5:3, 정규근사)
- 만족도-성취도 r ≈ 0.2~0.4 양의 상관
- 결측 5%, 이상치 5% 의도 주입
- seed 명시·재현 가능

[OUTPUT]
CSV + meta JSON(분포 파라미터, seed, 주입률).
```

### Step 3 — 전처리
```text
[TASK]
1. 결측 처리: 항목 수준 < 30% 결측 → 평균/중앙값 대체, ≥ 30% → 응답자 제외
2. 이상치: IQR 1.5배 + 도메인 한계 검사
3. 역코딩: reverse_coded=true 항목 (6 - x)
4. 카테고리 평균: 도메인별 평균 산출

모든 결정은 preprocess_log JSON에 사유 기록.

[OUTPUT]
정제 CSV + preprocess_log JSON.
```

### Step 4 — 통계
```text
[TASK]
1. 기술통계(평균·중앙값·SD·왜도·IQR)
2. 신뢰도(Cronbach's α, 목표 ≥ 0.7)
3. 집단 비교(t-test/ANOVA + Cohen's d 또는 η²)
4. 상관(피어슨 r)
5. 종단 비교(가능 시 paired t-test)

p-value 단독 인용 금지. 효과크기·실무 의의 동반.

[OUTPUT]
stats JSON + 한국어 보고서 Markdown.
```

### Step 5 — 시각화
```text
[TASK]
시청자별 산출:
- 학습자용: 개인 성취도 + 평균 비교 1페이지
- 강사용: 도메인별 분포 + 집단 비교 대시보드
- 기관용: 학습 단계 종단 변화 + 핵심 KPI

viz-style-guide의 색상·폰트·캡션 규칙 준수.

[OUTPUT]
HTML 대시보드 + PNG 차트.
```

## 응답 형식 강제 패턴
모든 호출 시 시스템 프롬프트 끝에 다음 추가:
```text
[STRICT]
- JSON/JSONL 외 다른 텍스트(설명·markdown·코드펜스) 출력 금지.
- 스키마 위반 시 1회 자체 수정 후 재출력.
```
