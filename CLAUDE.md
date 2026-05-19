# NCS 학습모듈 평가체계 자동화 프로젝트

NCS 학습모듈 **LM2001020231_23v5 (프로그래밍 언어 활용, 5수준, 3개월)** 기반 평가 문항 생성과 매월 만족도·성취도 분석을 자동화하는 두 개의 하네스를 운영한다.

## 하네스: 평가문항 (Harness 1)

**목표:** NCS PDF JSON을 기반으로 4개 평가 유형(체크리스트·지필주관·지필객관·포트폴리오·만족도) 문항을 학습 1·2·3 단계별로 자동 생성·검증한다.

**트리거:** "평가 문항 생성", "체크리스트 작성", "지필평가 만들어줘", "NCS 기반 문항", "포트폴리오 루브릭", 평가 문항 재실행·수정·보완 요청 시 → `pipeline-orchestrator` 스킬(H1 분기)을 사용하라.

**패턴:** Pipeline(주) + Expert Pool(보조) + Producer-Reviewer(보조)

## 하네스: 훈련성취도 평가 (Harness 2)

**목표:** 매월말 만족도·성취도 설문을 5단계 파이프라인(설문설계 → 더미데이터 → 전처리 → 통계 → 시각화)으로 처리하여 학습자·강사·교육기관용 대시보드와 발표 자료를 산출한다.

**트리거:** "만족도조사 분석", "성취도 평가", "1·2·3개월차 결과", "훈련 효과 분석", "대시보드 만들어줘", 결과 분석·재분석·시각화 수정 요청 시 → `pipeline-orchestrator` 스킬(H2 분기)을 사용하라.

**패턴:** Pipeline(주) + Expert Pool(보조) + Producer-Reviewer(보조) — 각 Step 종료 시 **Human Review Gate** 필수.

## 에이전트 vs 스킬 역할 분리

- **에이전트 = '누가(WHO)'** — 역할·원칙·통신 프로토콜
- **스킬 = '어떻게(HOW)'** — 실제 작업 방법·기준·출력 형식
- `pipeline-orchestrator/SKILL.md` = 스킬의 특수형. 두 하네스의 전체 파이프라인을 엮고 Human Gate를 관리.

## 구성 현황 (총 20 agents + 11 skills)

**Harness 1 평가문항 (9 agents):**
Producer 5 — checklist-generator, written-exam-subjective, written-exam-objective, portfolio-rubric-generator, satisfaction-generator
Reviewer 4 — ncs-validator, difficulty-validator, duplicate-filter, code-validity-checker

**Harness 2 훈련성취도 (11 agents):**
Producer 5 — survey-designer, data-simulator, preprocessing-analyst, statistics-analyst, visualization-analyst
Reviewer 6 — survey-reviewer, data-validator, data-quality-reviewer, stats-reviewer, viz-reviewer, insight-reviewer

**Skills 11종:**
pipeline-orchestrator(특수형) · ncs-module-parsing · rag-retrieval · item-json-schema · prompt-templates · claude-api-client · korean-likert-scale · learning-unit-mapping · dummy-data-generation · descriptive-stats · viz-style-guide

## 파이프라인 단계 매핑 (스펙 `03.하네스설계` E. 파이프라인 기준)

### Harness 1 — 평가문항 (차수별 출시 사이클)

| 차수 | 사이클 | Producer | Reviewer(병렬) |
|------|--------|----------|----------------|
| 1개월차 말 | 학습1 체크리스트 | checklist-generator | ncs-validator, difficulty-validator, duplicate-filter |
| 1개월차 말 | 학습1 만족도 | satisfaction-generator | ncs-validator, duplicate-filter |
| 2개월차 말(중간) | 학습2 체크리스트 | checklist-generator | ncs-validator, difficulty-validator, duplicate-filter |
| 2개월차 말(중간) | 지필 주관 | written-exam-subjective | ncs-validator, difficulty-validator, duplicate-filter, code-validity-checker |
| 2개월차 말(중간) | 지필 객관 | written-exam-objective | ncs-validator, difficulty-validator, duplicate-filter |
| 2개월차 말 | 학습2 만족도 | satisfaction-generator | ncs-validator, duplicate-filter |
| 3개월차 말(최종) | 학습3 체크리스트 | checklist-generator | ncs-validator, difficulty-validator, duplicate-filter |
| 3개월차 말(최종) | 포트폴리오 루브릭 | portfolio-rubric-generator | ncs-validator, duplicate-filter |
| 3개월차 말 | 학습3 만족도 | satisfaction-generator | ncs-validator, duplicate-filter |

### Harness 2 — 훈련성취도 (5단계 순차)

| Step | 단계 | Producer (Expert Pool) | Reviewer (Producer-Reviewer) | Human Gate 산출물 |
|------|------|----|----|----|
| ① | 설문설계 | survey-designer | survey-reviewer | `output/h2/survey_{L}.xlsx` + review |
| ② | 더미데이터 | data-simulator | data-validator(기술) + data-quality-reviewer(도메인) | `output/h2/dummy_data_summary_{L}.md` |
| ③ | 전처리 | preprocessing-analyst | data-validator(기술) + data-quality-reviewer(도메인) | `output/h2/preprocess_report_{L}.md` |
| ④ | 기초통계 | statistics-analyst | stats-reviewer(통계 방법) + insight-reviewer(해석) | `output/h2/stats_report_{L}.md` |
| ⑤ | 시각화 | visualization-analyst | viz-reviewer(가독성) + insight-reviewer(해석) | `output/h2/dashboard_{L}.html` + 핵심 3개 |

> 단계별 Human Review Gate 체크리스트 5개씩은 `pipeline-orchestrator/SKILL.md` 참조.

### 스펙(시트) 명칭 → 실제 파일 매핑

| 스펙 명칭 (시트) | 실제 파일 | 비고 |
|---|---|---|
| `data-preprocessor` | `preprocessing-analyst` | 명칭 표준화 |
| `preprocessing-reviewer` | `data-validator` + `data-quality-reviewer` | 기술/도메인 분리(2026-05-15 확장) |
| `statistical-analyst` | `statistics-analyst` | 명칭 표준화 |
| `insight-reviewer`(④ 단독) | `stats-reviewer` + `insight-reviewer` | 통계방법/해석 분리(2026-05-15 확장) |
| `insight-reviewer`(⑤ 단독) | `viz-reviewer` + `insight-reviewer` | 가독성/해석 분리(2026-05-15 확장) |

## 공통 운영 원칙

- 각 단계는 Human Review Gate 없이 자동 진행하지 않는다. `AskUserQuestion`으로 사람 승인을 받는다.
- 중간 산출물은 `_workspace/h{1,2}/`, 최종 산출물은 `output/h{1,2}/`에 저장한다 — 감사 추적용으로 `_workspace/`는 보존한다.
- **버전 누적:** 재시도 시 v1 → v2 → v3 누적 저장(이전 버전 덮어쓰지 않음). 최대 v3까지, 이후 사람 개입 플래그.
- 모든 Agent 호출은 `model: "opus"` 사용.
- 산출 형식은 자유 (Markdown·HTML 대시보드 권장). 발표 7분 제한 → 핵심 차트 3개 별도 표시.

## 변경 이력

| 날짜 | 변경 내용 | 대상 | 사유 |
|------|----------|------|------|
| 2026-05-14 | 초기 구성: 두 하네스 18 agents + 10 skills + 2 orchestrators | 전체 | 팀 프로젝트 하네스 설계 과제 |
| 2026-05-15 | 신규 에이전트 2개 추가(data-validator, insight-reviewer) → 총 20 agents | H2 | 기술 검증과 해석 검증을 도메인 판단·시각화 검증과 분리 |
| 2026-05-15 | 스킬 10개 폐기 → 새 11개 작성(기술 컴포넌트 단위 재편) | 전체 | 도메인 묶음 스킬을 책임 단위로 분해, pipeline-orchestrator로 두 오케스트레이터 통합 |
| 2026-05-17 | H1 에이전트 9개에 파이프라인 단계 라벨 추가(frontmatter + 본문) | H1 | 스펙 `03.하네스설계` E.파이프라인 점검 결과, H2는 "Pipeline Step N" 라벨이 있었으나 H1은 누락되어 시기·사이클 명시 |
| 2026-05-17 | `pipeline-orchestrator` 보강: H1 차수 컬럼 / Human Review Gate 체크리스트 단계별 / 버전 누적(v1→v2→v3) 정책 | 스킬 | 스펙의 단계별 체크리스트와 재작업 버전 누적 컨벤션 반영 |
| 2026-05-17 | CLAUDE.md에 파이프라인 단계 매핑 표 + 스펙↔실제 명칭 매핑 추가 | 전체 | 시트 평가 시 외부 검토자가 매핑을 즉시 파악 가능하도록 |
| 2026-05-17 | `.claude/settings.json` 골격 신규 생성(model·output_style·permissions) | 전체 | 스펙 B 폴더 구조에 명시된 파일 누락 보완 |
