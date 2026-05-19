# NCS 평가체계 자동화 — 진행 현황 정리

> **작성일:** 2026-05-19  
> **프로젝트:** 한국기술교육대학교 학부 직업능력개발훈련평가 팀 프로젝트  
> **기준 모듈:** NCS 학습모듈 **LM2001020231_23v5** (프로그래밍 언어 활용, 5수준, 3개월)  
> **발표 제약:** 7분 (핵심 차트 3개 별도)

---

## 0. 한눈에 보는 요약

| 지표 | 값 |
|---|---|
| 하네스 | 2개 (H1 평가문항 · H2 훈련성취도) |
| 에이전트 | 20개 (H1 9 + H2 11) |
| 스킬 | 11개 |
| 완료 사이클 | H1 1개월차 (2/2) · H1 2개월차 (4/4, Gate 승인 완료) · H1 3개월차 (3/3, Gate 승인 완료) · H2 Step 1~4 (Step 4 Gate PASS) |
| 진행 중 | 없음 — 시각화 직전까지 완료 |
| 보류 | H2 Step 5 시각화(사용자 지시로 제외), 지필주관 실행 검증, 과제 브리프 xlsx 03~06 시트 |
| 멈춤 지점 | 2026-05-19 — `output/h1/M3_gate_report.md` 작성 및 `PROGRESS.md` 갱신 후, Step 5 시각화 미진입 |

---

## 1. 프로젝트 목표

NCS 학습모듈 LM2001020231_23v5 (3개월 과정) 기반으로 두 개의 자동화 하네스를 설계·운영:

- **하네스 1 (평가문항):** 체크리스트 · 지필 주관 · 지필 객관 · 포트폴리오 · 만족도 5종을 학습 1·2·3 단계별로 자동 생성·검증
- **하네스 2 (훈련성취도):** 매월말 만족도·성취도 설문을 **설문설계 → 더미데이터 → 전처리 → 통계 → 시각화** 5단계 파이프라인으로 처리

**팀 합의 (수정 금지):**
- 주 패턴: Pipeline
- 보조 패턴: Expert Pool + Producer-Reviewer
- 단계별 Human Review Gate 필수

---

## 2. 하네스 구성 현황

### 2-1. H1 평가문항 — 9 agents

| 역할 | 에이전트 |
|---|---|
| Producer (5) | checklist-generator · written-exam-subjective · written-exam-objective · portfolio-rubric-generator · satisfaction-generator |
| Reviewer (4) | ncs-validator · difficulty-validator · duplicate-filter · code-validity-checker |

### 2-2. H2 훈련성취도 — 11 agents

| 역할 | 에이전트 |
|---|---|
| Producer (5) | survey-designer · data-simulator · preprocessing-analyst · statistics-analyst · visualization-analyst |
| Reviewer (6) | survey-reviewer · data-validator · data-quality-reviewer · stats-reviewer · viz-reviewer · insight-reviewer |

### 2-3. 스킬 11종

```
pipeline-orchestrator (특수형)  · ncs-module-parsing       · rag-retrieval
item-json-schema                · prompt-templates         · claude-api-client
korean-likert-scale             · learning-unit-mapping    · dummy-data-generation
descriptive-stats               · viz-style-guide
```

---

## 3. 진행 타임라인

| 일자 | 마일스톤 |
|---|---|
| 2026-05-14 | 초기 구성 — 18 agents + 10 skills + 2 orchestrators |
| 2026-05-15 | data-validator · insight-reviewer 추가(총 20), 스킬 11개 재편, pipeline-orchestrator 통합 |
| 2026-05-17 | H1 9개에 파이프라인 단계 라벨, orchestrator 보강(v1→v2→v3 정책), CLAUDE.md 매핑 표, `.claude/settings.json` 신설 |
| 2026-05-17 | **H2 Step 1·2 완료** (설문설계 v1, 더미데이터 v1→v2→v3, NCS JSON 입력 확정) |
| 2026-05-18 | **H1 1개월차 사이클 완료** (학습1 체크리스트 v2 + M1 만족도 v1) |
| 2026-05-19 | **H2 Step 3·4 완료**, **H1 2개월차 4 사이클 완료 및 Gate 승인 완료** (체크리스트 L2 + 지필주관 + 지필객관 + M2 만족도). 사용자 지시에 따라 H2 Step 5 시각화 제외 |
| 2026-05-19 | **H1 3개월차 3 사이클 완료 및 Gate 승인 완료** (학습3 체크리스트 v1 + 최종 포트폴리오 루브릭 v1 + M3 만족도 v1). 시각화 산출물 없음 |

---

## 4. H1 평가문항 — 사이클별 현황

### 4-1. 1개월차 말 (학습1 종료) — ✅ Gate 승인

| 사이클 | Producer | Reviewer 결과 | 산출물 |
|---|---|---|---|
| 학습1 체크리스트 | v1 → v2 (CL-L1-005 보정) | ncs v2 pass 10/10, difficulty pass, duplicate pass | `_workspace/h1/01_producer_checklist_L1_v{1,2}.json` · `output/h1/checklist_L1_v{1,2}.md` |
| 학습1 만족도 (M1) | v1 (1회 통과) | ncs pass 14/14, duplicate pass | `_workspace/h1/01_producer_satisfaction_M1_v1.json` · `output/h1/satisfaction_M1_v1.md` |
| Gate 보고서 | — | — | `output/h1/M1_gate_report.md` |

**핵심 수치:**
- CL-L1: 카테고리 5:5 (설계서_기획_도출 / 오류_식별_수정), 난이도 2:5:3, 능력단위 요소 1.1×3 / 1.2×3 / 1.3×4
- M1: Likert 12 + 개방형 2, reverse_coded 4 (SS-003/006/009/012), H2 v1.1과 6/12 cross-harness 재사용

---

### 4-2. 2개월차 말 (중간평가) — ✅ Gate 승인 완료

| 사이클 | Producer | Reviewer 결과 | 산출물 |
|---|---|---|---|
| 학습2 체크리스트 | v1 → v2 (CL-L2-006/008/009 보정) | ncs v2 pass 10/10, difficulty pass, duplicate pass | `_workspace/h1/01_producer_checklist_L2_v{1,2}.json` · `output/h1/checklist_L2_v{1,2}.md` |
| 지필 주관식 (WS) | v1 (1회 통과) | ncs pass 10/10, difficulty pass, duplicate pass, **code-validity conditional** (정적 폴백 통과, 실행 검증 잔존) | `_workspace/h1/01_producer_writtensubj_v1.json` · `output/h1/written_subjective_v1.md` |
| 지필 객관식 (WO) | v1 → v2 (NCS 4건 + 정답 분포 + WO-009 코드 적용형 전면 변형) | ncs v2 pass 10/10, difficulty v2 pass, duplicate pass | `_workspace/h1/01_producer_writtenobj_v{1,2}.json` · `output/h1/written_objective_v{1,2}.md` |
| 학습2 만족도 (M2) | v1 (1회 통과) | ncs pass 14/14, duplicate pass | `_workspace/h1/01_producer_satisfaction_M2_v1.json` · `output/h1/satisfaction_M2_v1.md` |
| Gate 보고서 | — | 사용자 지시에 따라 현재 버전 채택 승인 완료 | `output/h1/M2_gate_report.md` |

**핵심 수치:**
- CL-L2: 5:5, 2:5:3, 학습2 키워드(UML·SOLID·OOP 4대 특성·명사 분석 BCE)
- WS: C 5 + Java 5, 빈칸 채우기 + acceptable_variants, 정적 분석 폴백 10/10 통과
- WO: 4지선다, 학습1·2 각 5, 난이도 2:5:3, **정답 분포 v1 ④=0 → v2 ①2/②4/③2/④2 균등화**, WO-009 Animal/Dog/Cat 오버라이딩 코드 적용형
- M2: Likert 12 + 개방형 2, reverse_coded 4 (SS-017/020/023/026), M1↔M2 종단 비교 가능, SS-025 지필평가 채점 피드백 신규 항목

**미해결 1건:**
- 지필 주관식 사람 실행 검증 — MinGW gcc / JDK17·JUnit5 환경 부재로 정적 폴백만 통과. 3개월차 시작 전 1회 처리 권고.

---

### 4-3. 3개월차 말 (최종) — ✅ Gate 승인 완료

| 사이클 | Producer | Reviewer 결과 | 산출물 |
|---|---|---|---|
| 학습3 체크리스트 | v1 (1회 통과) | ncs pass 10/10, difficulty pass, duplicate pass | `_workspace/h1/01_producer_checklist_L3_v1.json` · `output/h1/checklist_L3_v1.md` |
| 최종 포트폴리오 루브릭 | v1 (1회 통과) | ncs pass 6/6, duplicate pass | `_workspace/h1/01_producer_portfolio_L3_v1.json` · `output/h1/portfolio_rubric_L3_v1.md` |
| 학습3 만족도 (M3) | v1 (1회 통과) | ncs pass 14/14, duplicate pass | `_workspace/h1/01_producer_satisfaction_M3_v1.json` · `output/h1/satisfaction_M3_v1.md` |
| Gate 보고서 | — | 사용자 지시에 따라 현재 버전 채택 승인 완료 | `output/h1/M3_gate_report.md` |

**핵심 수치:**
- CL-L3: 카테고리 5:5, 난이도 2:5:3, 학습3 키워드(기능 설계서·화면 설계서·인터페이스·컴포넌트·JavaScript/스크립트 구현·개발자 도구·콘솔 테스트)
- PF-L3: 6영역, 가중치 합계 1.00, 학습1~3 통합 능력 + 설계서 반영 + 최종 구현·테스트·발표 평가
- M3: Likert 12 + 개방형 2, reverse_coded 4 (SS-031/034/037/040), M1↔M2↔M3 종단 비교 가능, SS-039 최종 포트폴리오 루브릭 명확성 신규 항목

**시각화 제외 확인:**
- H2 Step 5, 대시보드, PNG/HTML 차트 산출물은 생성하지 않음.

---

## 5. H2 훈련성취도 — Step별 현황

### 5-1. Step 1 설문설계 — ✅ Gate 승인 (2026-05-17)

- Producer: survey-designer · v1 (만족도 + 성취도 2종)
- Reviewer: survey-reviewer (11건 약점 다듬음)
- **v1.1 patch (2026-05-17):** SAT-6.1·6.2 문장 .md 동기화
- 산출물: `output/h2/survey_satisfaction_design_v1.md` · `survey_achievement_design_v1.md` · `survey_design_review_v1.md`

### 5-2. Step 2 더미데이터 — ✅ Gate 승인 (2026-05-19)

- v1 → v2 → v3 누적
- **v1:** 도메인 fail (r=0.008, α=0.98, 직선응답 20%)
- **v2:** conditional pass (r=0.264, α 0.913, 성취도 직선응답 0%)
- **v3:** **검증 8개 전부 PASS** — 24명×3시점=72행 종단, 결측 0건, 만족도 5점 25.7%, 성취도 3점 29.6%, M1→M3 양의 트렌드, r=0.374, α 0.79~0.90
- 보정 정책: 잠재 상관 0.30→0.55→0.78, 카테고리 SD 0→0.4→0.5, item noise 0.45→0.6→0.65
- 산출물: `_workspace/h2/02_*_v{1,2,3}.{py,csv,json}` · `output/h2/dummy_data_summary_v{1,2,3}.md` · `demographic_mapping_v3.md`

### 5-3. Step 3 전처리 — ✅ Gate 승인 (2026-05-19)

- v1 (v1.1 로그 patch)
- 손실률 0.0%, 직선응답 0건, IQR 이상치 만족도 2건(R022, 제외 안 함)
- 도메인 평균: 만족도 6컬럼 + 성취도 5컬럼
- long-format: 만족도 1296행, 성취도 1008행
- Reviewer: data-validator conditional → pass, data-quality-reviewer conditional (reverse 0개 acquiescence 한계 명시)
- 산출물: `_workspace/h2/03_clean_{satisfaction,achievement}_v1_{wide,long}.csv` · `03_preprocess_log_v1.json` · `output/h2/preprocess_report_v1.md` · `step3_gate_report.md`

### 5-4. Step 4 통계 — ✅ v1 + v1.1 patch 완료 / Gate PASS

- Producer: statistics-analyst
- 핵심 수치: 만족도 종합 3.57, 성취도 종합 3.12, r=0.37~0.47, 학습2 M1→M3 d_z=3.11, 이전경험 L3 d=1.29 (p=0.027)
- Cronbach α: 만족도 18개 모두 ≥0.83, 성취도 14/15 ≥0.70
- Reviewer: stats-reviewer conditional 4건, insight-reviewer conditional (blocker 1 L3 권고 차별화 부재)
- **v1.1 patch 5건:** 연령 N 정정, L3 권고 차별화 3건, 단정 어휘 완화, 상관 CI 추정 폭, 메타 박스
- **미반영 (차기 v2 보존):** d_z 부트스트랩 CI, Bonferroni 다중비교, Friedman post-hoc Wilcoxon
- 산출물: `_workspace/h2/04_stats_v1.{py,json}` · `output/h2/stats_report_v1.md` · `step4_gate_report.md`
- Gate 결정: PASS. 단, 사용자 지시에 따라 Step 5 시각화는 이번 범위에서 제외하고 미실행.

### 5-5. Step 5 시각화 — ⏸️ 제외/미실행

사용자 지시로 시각화 작업은 제외. 현재 프로젝트 상태는 **시각화 직전까지 완료**이다. 이후 필요 시 `output/h2/step4_gate_report.md` 8장의 인계 사항을 입력으로 진행한다.

---

## 6. 산출물 인벤토리

### 6-1. 작업 루트

```
팀프로젝트_직능개훈/
├─ CLAUDE.md                                        # 프로젝트 헌장
├─ PROGRESS.md                                      # 본 문서
├─ plan.md                                          # 전체 기술 플랜
├─ LM2001020231_23v5_.프로그래밍+언어+활용_*.json    # NCS 입력 (357KB)
├─ 훈련만족도조사.xlsx                                # H2 설문 원본
├─ 훈련성취도평가.xlsx                                # H2 설문 원본
├─ .claude/
│   ├─ settings.json
│   ├─ agents/   (20개)
│   └─ skills/   (11개)
├─ _workspace/   (감사 추적용, 보존)
│   ├─ h1/
│   └─ h2/
└─ output/       (최종 산출물)
    ├─ h1/
    └─ h2/
```

### 6-2. H1 산출물 (`output/h1/`)

| 파일 | 사이클 | 버전 |
|---|---|---|
| `checklist_L1_v1.md` / `checklist_L1_v2.md` | 1개월차 학습1 체크리스트 | v1·v2 보존 |
| `satisfaction_M1_v1.md` | 1개월차 M1 만족도 | v1 |
| `M1_gate_report.md` | 1개월차 통합 Gate | ✅ 승인 |
| `checklist_L2_v1.md` / `checklist_L2_v2.md` | 2개월차 학습2 체크리스트 | v1·v2 보존 |
| `written_subjective_v1.md` | 2개월차 지필 주관식 | v1 |
| `written_objective_v1.md` / `written_objective_v2.md` | 2개월차 지필 객관식 | v1·v2 보존 |
| `satisfaction_M2_v1.md` | 2개월차 M2 만족도 | v1 |
| `M2_gate_report.md` | 2개월차 통합 Gate | ✅ 승인 완료 |
| `checklist_L3_v1.md` | 3개월차 학습3 체크리스트 | v1 |
| `portfolio_rubric_L3_v1.md` | 3개월차 최종 포트폴리오 루브릭 | v1 |
| `satisfaction_M3_v1.md` | 3개월차 M3 만족도 | v1 |
| `M3_gate_report.md` | 3개월차 통합 Gate | ✅ 승인 완료 |

### 6-3. H2 산출물 (`output/h2/`)

| 파일 | Step | 버전 |
|---|---|---|
| `survey_satisfaction_design_v1.md` / `survey_achievement_design_v1.md` | 1 설문설계 | v1 (v1.1 patch) |
| `survey_design_review_v1.md` | 1 검토 | v1 |
| `dummy_data_summary_v{1,2,3}.md` | 2 더미데이터 | v3 current |
| `demographic_mapping_v3.md` | 2 인구통계 | v3 |
| `preprocess_report_v1.md` | 3 전처리 | v1 (v1.1 로그 patch) |
| `step3_gate_report.md` | 3 Gate | ✅ 승인 |
| `stats_report_v1.md` | 4 통계 | v1 (v1.1 patch) |
| `step4_gate_report.md` | 4 Gate | ✅ PASS, Step 5 직전 완료 |

---

## 7. 핵심 정책·컨벤션

| 항목 | 값 |
|---|---|
| 모델 | `model: "opus"` 통일 |
| 버전 누적 | v1 → v2 → v3 (이전 보존, v3 이상 시 사람 개입) |
| Gate 통과 기준 | Reviewer 전체 pass / conditional 해소 + 사용자 승인 |
| 코사인 유사도 임계 | 0.85 (fail) / 0.5~0.85 (근접, 차원 확인) |
| 난이도 분포 | 상:중:하 = 2:5:3 (±10pp) |
| 만족도 분포 | 6:3:1 우편향 |
| 성취도 분포 | 상중하 2:5:3 |
| 결측·이상치 | 5% / 5% |
| 만족도-성취도 상관 | r ≈ 0.2~0.4 |
| 시드 | 2026 |
| `source_pages` 컨벤션 | **PDF 인쇄면 번호** (2026-05-19 통일) |
| Cross-harness 재사용 | M1 ↔ H2 v1.1 = 6/12 / M1 ↔ M2 ↔ M3 종단 정합성 확보 |

---

## 8. 다음 단계 후보

현재 요청 범위는 **시각화 직전까지 완료**로 종료. 다음 작업이 필요할 경우 선택 후보:

- **(A) H1 3개월차 사이클** — 완료 (학습3 체크리스트 + 포트폴리오 루브릭 + M3 만족도)
- **(B) H2 Step 4 v2 보강** — 부트스트랩 CI · Bonferroni · Friedman post-hoc 추가
- **(C) H2 Step 5 시각화** — 이번 요청에서는 제외. 추후 별도 지시가 있을 때만 진행
- **(D) 지필 주관식 사람 실행 검증** — MinGW gcc / JDK17·JUnit5 환경에서 acceptable_variants 검증

**보류 항목:**
- 원래 과제 브리프(`하네스 설계.txt`) Google Sheet 03·04·05·06 시트 채우기 — 자동 업로드 불가, 셀 단위 텍스트 초안 필요 시 별도 요청
- 하네스 실행 테스트 (`.claude/agents` 호출 데모)
- 결과 대시보드 배포 (가산점, 필수 아님)

---

## 9. 변경 이력 (CLAUDE.md 발췌)

| 날짜 | 변경 |
|---|---|
| 2026-05-14 | 초기 구성: 두 하네스 18 agents + 10 skills + 2 orchestrators |
| 2026-05-15 | data-validator · insight-reviewer 추가 (총 20), 스킬 11개 재편, pipeline-orchestrator 통합 |
| 2026-05-17 | H1 9개 파이프라인 단계 라벨, orchestrator 보강, CLAUDE.md 매핑 표, settings.json 신설 |
| 2026-05-18 | H1 1개월차 사이클 완료 + Gate 승인 |
| 2026-05-19 | H2 Step 2 v3 Gate 승인, Step 3 Gate 승인, Step 4 v1.1 patch / Gate PASS, H1 2개월차 4 사이클 완료 및 M2 Gate 승인, 사용자 지시에 따라 Step 5 시각화 제외 |
| 2026-05-19 | H1 3개월차 3 사이클 완료: 학습3 체크리스트 v1, 최종 포트폴리오 루브릭 v1, M3 만족도 v1, M3 Gate 승인 완료. 시각화 산출물 미생성 |
