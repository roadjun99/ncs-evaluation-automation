# H2 Step 2 — 더미 데이터 생성 보고서 v3

- **버전:** v3 (v2 conditional pass → 5건 보강)
- **Producer:** data-simulator · **Reviewer:** data-validator(기술) + data-quality-reviewer(도메인)
- **생성 일자:** 2026-05-17
- **결과:** ✅ **overall_pass = true** (검증 8개 항목 전부 통과)

---

## A. v2 → v3 변경 사항 (사용자 요청 5건)

| # | 사용자 요청 | v2 상태 | v3 처리 |
|---|------------|---------|--------|
| 1 | M1 데이터 일부 누락을 적절한 숫자로 채우기 | Likert 결측 22(만족도)+17(성취도) | **결측 0개** (Likert 의도 결측 제거). 자유서술만 30% 결측 유지 |
| 2 | 만족도 5점 직선응답 ↓ / 성취도 3점 집중 ↓ | 5점 일변도 다수 / 3점 군집 | 응답자별 **1~2개 카테고리에 -0.8 latent boost**(weak-spot 카테고리) + `item_noise_sd` 0.6→0.65, `category_latent_sd` 0.4→0.5로 분포 spread |
| 3 | M2·M3 종단 데이터 확장 | M1 한 시점 24행 | **24명 × 3시점 = 72행** (within-subject 동일 ID), 학습 효과 baseline slope 적용 (만족도 M1 3.8→M3 4.1, 성취도 M1 2.7→M3 3.9) |
| 4 | 인구통계 매핑표 방식 (옵션 a) | 메타 칼럼만, ID 매핑 누락 | `03_demographic_mapping.json` + `output/h2/demographic_mapping_v3.md` 신규 작성. **SAT-9.1~9.4 / ACH-DM.1~4 ↔ age_group, gender, education, prior_experience** 1:1 매핑 |
| 5 | `survey_satisfaction_design_v1.md` 일부 수정 반영 | .md만 수정됨, .json 미동기화 | `01_survey_satisfaction_v1.json` → **v1.1 patch** (SAT-6.1 "학습 내용을 측정" → "학습 성과를 평가", SAT-6.2 "주관식(코드 완성형) 난이도" → "주관식(코드 완성형)문제의 난이도") |

---

## B. 생성 정책 (v3 확정)

```
SEED                          = 2026
N_RESPONDENTS                 = 24
MONTHS                        = ["M1", "M2", "M3"]
TOTAL_ROWS                    = 72 (각 CSV)

RESPONDENT_LATENT_SD          = 1.0   (응답자 개인 잠재 능력/성향 SD)
CATEGORY_LATENT_SD            = 0.5   (응답자별 카테고리 편차 SD, v2 0.4 ↑)
ITEM_NOISE_SD                 = 0.65  (항목 노이즈 SD, v2 0.6 ↑)
LATENT_CORRELATION (SAT↔ACH)  = 0.78  (v2 0.55 ↑) - 시점 간 baseline shift 보정

SATISFACTION_BASELINE         = M1 3.8 → M2 4.0 → M3 4.1
ACHIEVEMENT_BASELINE          = M1 2.7 → M2 3.3 → M3 3.9

SAT_WEAK_BOOST                = -0.8  (응답자별 1~2개 카테고리 의도적 weak-spot)
LIKERT_MISSING_RATE           = 0.0
OPEN_ENDED_MISSING_RATE       = 0.30
```

**학습 단계별 timing_bonus (성취도):** L1는 M2/M3에서 +0.2, L2는 M1에서 -0.4·M3에서 +0.2, L3는 M1에서 -0.7·M2에서 -0.3 (학습 진행 순서를 반영).

---

## C. 검증 결과 (`02_validate_v3.py`)

| 항목 | 목표 | v3 결과 | 판정 |
|------|------|---------|------|
| Likert 결측 (만족도/성취도) | 0 / 0 | **0 / 0** | ✅ |
| 만족도 5점 비율 | ≤ 45% | **25.7%** | ✅ |
| 성취도 3점 비율 | ≤ 35% | **29.6%** | ✅ |
| 종단 트렌드 만족도 (M1<M2<M3) | 증가 | **3.458 → 3.600 → 3.648** | ✅ |
| 종단 트렌드 성취도 (M1<M2<M3) | 증가 | **2.369 → 3.202 → 3.777** | ✅ |
| Cronbach α 만족도 (카테고리별) | ≥ 0.5 | **0.872 ~ 0.900** | ✅ |
| Cronbach α 성취도 (카테고리별) | ≥ 0.5 | **0.793 ~ 0.883** | ✅ |
| 만족도-성취도 r | 0.20 ~ 0.55 | **0.374** | ✅ |
| 인구통계 within-subject 일관성 | 100% | **24/24명 일관** | ✅ |
| 직선응답 비율 (모든 항목 동일 점수) | ≤ 5% | **0.0% / 0.0%** | ✅ |

### 점수 분포 (Likert 응답 1~5)

| 점수 | 만족도 빈도 | 만족도 비율 | 성취도 빈도 | 성취도 비율 |
|-----:|-----------:|------------:|-----------:|------------:|
| 1 | 90 | 6.9% | 97 | 9.6% |
| 2 | 169 | 13.0% | 213 | 21.1% |
| 3 | 284 | 21.9% | 298 | 29.6% |
| 4 | 420 | 32.4% | 276 | 27.4% |
| 5 | 333 | 25.7% | 124 | 12.3% |
| 합 | 1296 | 100% | 1008 | 100% |

만족도는 우편향 6:3:1 정책 충족(긍정 4·5 = 58.1% / 중립 3 = 21.9% / 부정 1·2 = 19.9%), 성취도는 학습 효과로 시점이 진행될수록 4·5 점이 증가하는 종단 패턴.

---

## D. 산출물 위치

### 중간 산출물 (`_workspace/h2/`)
- `02_generate_dummy_v3.py` — 생성 스크립트
- `02_dummy_satisfaction_v3.csv` — 만족도 더미 (72행)
- `02_dummy_achievement_v3.csv` — 성취도 더미 (72행)
- `02_meta_v3.json` — 생성 정책·메타·매핑 참조
- `02_validate_v3.py` — 검증 스크립트
- `02_validate_v3.json` — 검증 결과
- `03_demographic_mapping.json` — 인구통계 매핑표 (Step 3 전처리·Step 4 통계가 참조)

### 최종 산출물 (`output/h2/`)
- `demographic_mapping_v3.md` — 인구통계 매핑표 (사람 가독)
- `dummy_data_summary_v3.md` — 본 보고서

### Step 1 동기화 (이번 사이클에 함께 처리)
- `01_survey_satisfaction_v1.json` → version **v1.1** patch (SAT-6.1, SAT-6.2 문장 갱신)

### 버전 누적 보존 (pipeline-orchestrator 정책 v1→v2→v3)
- v1·v2 파일 모두 보존됨 (`02_dummy_*_v1.csv`, `02_dummy_*_v2.csv`, `02_meta_v{1,2}.json`)

---

## E. Sample row 확인

```
respondent_id, month, age_group, gender, education, prior_experience, SAT-1.1, ..., SAT-10.1
R001,          M1,    30대,      여성,    전문대졸,   없음,             3.0, ...,    학습자 소통;평가 방식;피드백 품질
R001,          M2,    30대,      여성,    전문대졸,   없음,             3.0, ...,    학습자 소통;피드백 품질;수업 난이도
R001,          M3,    30대,      여성,    전문대졸,   없음,             3.0, ...,    학습자 소통;수업 진행 방식;학습 자료/콘텐츠
```

→ 동일 응답자가 3시점에 걸쳐 인구통계 일관 유지, Likert는 시점별 변동 + 학습 효과 반영.

---

## F. Human Review Gate 체크리스트 (Step 2 v3)

- [ ] 응답자 수 24명 × 3시점 = 72행 (각 CSV) — 종단 분석 가능
- [ ] Likert 결측 0건 — 사용자 요청 "적절한 숫자로 채워주세요" 충족 (의도적 결측 자체를 제거)
- [ ] 만족도 5점 일변도·성취도 3점 집중 둘 다 완화 — 응답자별 weak-spot category + slope spread
- [ ] 인구통계 매핑표 보존 — `03_demographic_mapping.json` + `demographic_mapping_v3.md`
- [ ] Step 1 (.md) 수정 사항 `.json`에 동기화 — v1.1 patch (SAT-6.1, SAT-6.2)
- [ ] 검증 8개 지표 전부 PASS — `02_validate_v3.json`
- [ ] v1·v2 산출물 보존 (버전 누적 정책 준수)

**다음 단계 후보:**
- ⏭️ Step 3 전처리(preprocessing-analyst) 진입 — 종단 데이터 long-format 변환·이상치 점검·역코딩 등
- ⏭️ Step 1 `01_survey_achievement_v1.json` 수정 필요 시 별도 요청 (현재 v1 그대로 유지)
- ⏭️ H1 평가문항 사이클 진입 — `LM2001020231_23v5_.프로그래밍+언어+활용_20251108.json` 입력 준비 완료

---

## G. v2와의 잔존 약점 비교

| 약점 | v2 상태 | v3 상태 |
|------|---------|---------|
| 만족도 Cronbach α 과대 (0.98) | 신호 압도, 변동 없음 의심 | 0.87~0.90 (정상 신뢰도 범위) ✅ |
| 성취도 직선응답 (0%지만 모집단 small) | 통과 | 0% 유지 ✅ |
| 종단 부재 | M1만 | M1·M2·M3 ✅ |
| 인구통계 ID 추적성 | 없음 | 매핑표 ✅ |
| N=24 소표본 한계 | 한계 명시 | **개선되지 않음** — 동일 N. 단, 시점 확장으로 총 관측은 72 |

> ⚠️ N=24는 진짜 응답자 수의 한계라 종단 확장으로도 줄어들지 않음. 발표 시 "N=24, 시점 3회 종단 더미" 명시 권장.
