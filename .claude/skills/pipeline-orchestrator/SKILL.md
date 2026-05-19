---
name: pipeline-orchestrator
description: NCS 평가 하네스(H1 평가문항, H2 훈련성취도) 두 워크플로우를 5단계 파이프라인으로 엮어 실행한다. 각 단계 종료 시 Human Review Gate, Producer-Reviewer 재시도 정책(최대 2회), 산출물 저장 위치(_workspace, output)를 통제한다. 평가 문항 생성·만족도 분석·결과 시각화·재실행·특정 단계만 재실행 요청 시 반드시 이 스킬을 사용.
---

# pipeline-orchestrator (스킬의 특수형 — 전체 파이프라인 제어)

## 적용 범위
- **Harness 1 (평가문항):** NCS 학습 1·2·3 × 평가 유형 5종(CL / WE-SBJ / WE-OBJ / PF / SS) — 차수(1·2·3개월)에 따라 출시 사이클이 다름
- **Harness 2 (훈련성취도):** Step 1 설문설계 → Step 2 더미데이터 → Step 3 전처리 → Step 4 통계 → Step 5 시각화 — 매월말 5단계 순차

## 공통 흐름
각 Step은 다음 4단계로 구성된다.

1. **Producer 실행** — 해당 Step의 생성 에이전트 호출 (Expert Pool 패턴)
2. **Reviewer 검증** — 동일 Step의 검토 에이전트 호출 (병렬 가능)
3. **재시도 판정** — verdict가 `fail` 또는 `conditional`이면 Producer 재호출 (최대 2회) — **버전 누적**: v1 → v2 → v3
4. **Human Review Gate** — `output/h{1,2}/` 산출물을 사람에게 제시, `AskUserQuestion`으로 승인 받음. 체크리스트(아래)에 모두 ✓ 표시되어야 통과.

## Harness 1 단계별 Producer-Reviewer 매핑

| 차수 | 사이클 | Producer | Reviewer(병렬) | 출시 시점 |
|------|--------|----------|----------------|----------|
| 1개월차 | CL-학습1 체크리스트 | checklist-generator | ncs-validator, difficulty-validator, duplicate-filter | 1개월차 말 |
| 1개월차 | SS-학습1 만족도 | satisfaction-generator | ncs-validator, duplicate-filter | 1개월차 말 |
| 2개월차 | CL-학습2 체크리스트 | checklist-generator | ncs-validator, difficulty-validator, duplicate-filter | 2개월차 말(중간평가) |
| 2개월차 | WE-SBJ 지필주관 | written-exam-subjective | ncs-validator, difficulty-validator, duplicate-filter, code-validity-checker | 2개월차 말(중간평가) |
| 2개월차 | WE-OBJ 지필객관 | written-exam-objective | ncs-validator, difficulty-validator, duplicate-filter | 2개월차 말(중간평가) |
| 2개월차 | SS-학습2 만족도 | satisfaction-generator | ncs-validator, duplicate-filter | 2개월차 말 |
| 3개월차 | CL-학습3 체크리스트 | checklist-generator | ncs-validator, difficulty-validator, duplicate-filter | 3개월차 말 |
| 3개월차 | PF 포트폴리오 | portfolio-rubric-generator | ncs-validator, duplicate-filter | 3개월차 말(최종) |
| 3개월차 | SS-학습3 만족도 | satisfaction-generator | ncs-validator, duplicate-filter | 3개월차 말 |

## Harness 2 단계별 Producer-Reviewer 매핑

| Step | 단계 | Producer | Reviewer | 산출물 |
|------|------|----------|----------|--------|
| 1 | 설문설계 | survey-designer | survey-reviewer | `01_survey_design_L{N}.xlsx/.json` |
| 2 | 더미데이터 | data-simulator | data-validator(기술) + data-quality-reviewer(도메인) | `02_dummy_L{N}.csv` + meta |
| 3 | 전처리 | preprocessing-analyst | data-validator(기술) + data-quality-reviewer(도메인) | `03_clean_L{N}.csv` + preprocess_log |
| 4 | 통계 | statistics-analyst | stats-reviewer(통계 방법) + insight-reviewer(해석) | `04_stats_L{N}.json` |
| 5 | 시각화 | visualization-analyst | viz-reviewer(가독성) + insight-reviewer(해석) | `05_viz_L{N}.html` + PNG 묶음 + final_report |

> **스펙 매핑 주의:** 엑셀 시트 `03.하네스설계` E. 파이프라인의 스펙 명칭(`data-preprocessor`, `preprocessing-reviewer`, `statistical-analyst`)은 실제 파일에서 `preprocessing-analyst`, `data-quality-reviewer`, `statistics-analyst`로 표준화되어 있다. ③④⑤ Reviewer는 2026-05-15에 기술 검증·해석 검증·가독성 검증으로 의도적으로 분리(스펙 1인 → 실제 2인).

## Human Review Gate 체크리스트 (단계별)

### H2 Step 1 — 설문설계
- [ ] 이중질문 없음
- [ ] 부정표현 자제(필요 시 명시·역코딩 표시)
- [ ] 응답자가 모를 수 없는 정보 요구 없음
- [ ] 5점 척도 일관성
- [ ] 학습 1·2·3 자기효능감 모두 포함

### H2 Step 2 — 더미데이터
- [ ] 표본 N 충족
- [ ] 변수(컬럼) 명세 일치
- [ ] Likert 1~5 범위
- [ ] 결측률 가정 충족(5~10%)
- [ ] 분포 현실성(만족도 우편향 6:3:1)
- [ ] 직선 응답(스트레이트 라이닝) 없음
- [ ] 집단변수 분포 균형

### H2 Step 3 — 전처리
- [ ] 결측 처리 규칙 일관
- [ ] 이상값 탐지 기준 명시
- [ ] 역코딩 정확(부정형 → (6−x))
- [ ] 집단변수 인코딩 일관
- [ ] 처리 후 데이터 손실률 ≤ 10%

### H2 Step 4 — 기초통계
- [ ] N 한계 명시
- [ ] p값 + 효과크기 동시 보고
- [ ] 정규성·등분산 가정 확인
- [ ] 비모수 교차 검증(Kruskal-Wallis/Spearman) 수행 또는 사유
- [ ] 학습 단계별 차이 해석 명시

### H2 Step 5 — 시각화
- [ ] 축 라벨·단위 명시
- [ ] 색 의미 일관성 + 색맹 친화
- [ ] 캡션에 데이터 범위 명시
- [ ] 더미데이터 기반·일반화 불가 명시
- [ ] 학습자에게 직관적인 해석 제공
- [ ] 발표 7분 핵심 차트 3개 별도 표시

### H1 — 평가문항 사이클 공통
- [ ] NCS 능력단위 매핑 정합 (ncs-validator pass)
- [ ] 난이도 분포 상:중:하 = 2:5:3 ± 10%p (지필·체크리스트만)
- [ ] 코사인 유사도 < 0.85 (duplicate-filter pass)
- [ ] 주관식 코드 구문 오류 0 (지필주관만)
- [ ] 학습 단계 라벨이 능력단위와 일치
- [ ] `source_pages`(NCS PDF 출처) 명시

## 재시도 정책

| 시도 | 조건 | 행동 | 버전 |
|------|------|------|------|
| v1 | 최초 생성 | Producer 단독 호출 | _v1 저장 |
| v2 | Reviewer verdict ∈ {fail, conditional} | Producer 재호출 + Reviewer 피드백 컨텍스트 첨부 | _v2 저장 (v1 보존) |
| v3 | v2 후에도 fail | 사람 개입 플래그, `AskUserQuestion`으로 중단/강행 결정 | _v3 또는 종료 |
| 충돌 | Reviewer 간 verdict 충돌 | H1: `ncs-validator > difficulty-validator > duplicate-filter` 우선. H2: `data-validator(기술) > data-quality-reviewer(도메인)`, `stats-reviewer > insight-reviewer` 우선 | — |

## Human Review Gate 발동 시점
- 각 Step Producer-Reviewer 사이클 종료 직후 (개별 Step 단위)
- 학습 단계(H1) 또는 차수(H2 매월) 종료 시 통합 Gate

질문 형식:
```
다음 Step으로 진행할까요?
- 이번 Step 산출물: output/h{1,2}/<file>
- 검토 결과: pass | conditional | fail
- 미체크 항목: <체크리스트 항목>
- 다음 Step: <next step>
```

## 산출물 저장 규칙
- **중간 산출물(감사 추적용, 절대 삭제 금지):** `_workspace/h{1,2}/<step_num>_<role>_<topic>_<learning>_v{N}.{json,csv,md}`
- **최종 산출물(사람이 보는 결과):** `output/h{1,2}/<topic>_<learning>.{md,html,pdf,png,xlsx}`

파일명 컨벤션 예:
- H1: `01_producer_checklist_L1_v1.json`, `02_review_ncs_L1_v1.json`, `01_producer_checklist_L1_v2.json` (재시도)
- H2: `01_survey_design_L1_v1.xlsx`, `02_dummy_L1_v1.csv`, `03_clean_L1_v1.csv`, `04_stats_L1_v1.json`, `05_viz_L1_v1.html`

## 부분 재실행 패턴
사용자가 "체크리스트 학습 2만 다시" 또는 "Step 4 다시"라고 요청하면:
1. 해당 Step의 `_workspace/` 산출물 백업 (`*.bak`)
2. 해당 Producer 단독 재호출 + 동일 Reviewer 사이클 (v 번호는 누적)
3. 후속 Step이 이미 진행된 경우 사용자에게 후속 재실행 여부 질의

## 모델 정책
- 모든 Agent 호출 시 `model: "opus"` 사용 (CLAUDE.md 공통 원칙)
