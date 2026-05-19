# H2 Step 4 Human Review Gate 보고서

| 항목 | 값 |
|---|---|
| 사이클 | H2 Step 4 (statistics-analyst Producer + stats-reviewer/insight-reviewer Reviewer) |
| 일자 | 2026-05-19 |
| 입력 | Step 3 v1 정제 데이터 (만족도 wide 72×39 / long 1296, 성취도 wide 72×31 / long 1008) + Step 3 caveats 3건 |
| Producer 산출 | v1 |
| Patch | v1.1 (텍스트 보강, 통계 재산출 없음) |
| Reviewer | stats-reviewer + insight-reviewer 병렬 |
| Gate 상태 | ✅ PASS — Step 5 직전 완료, 시각화 작업 제외 |

---

## 1. 핵심 산출물

| 파일 | 경로 |
|---|---|
| 분석 스크립트 | `_workspace/h2/04_stats_v1.py` |
| 머신리더블 결과 | `_workspace/h2/04_stats_v1.json` (v1.1 patch 적용) |
| 한국어 보고서 | `output/h2/stats_report_v1.md` (v1.1 patch 적용) |
| stats-reviewer 결과 | `_workspace/h2/04_stats_review_v1.json` |
| insight-reviewer 결과 | `_workspace/h2/04_insight_review_v1.json` |
| v1.1 patch notes | `_workspace/h2/04_patch_notes_v1.1.md` |

---

## 2. 핵심 수치 5개

1. **만족도 종합**: 평균 3.57/5점 (전 시점 풀링, N=72)
2. **성취도 종합**: 평균 3.12/5점 (전 시점 풀링, N=72)
3. **만족도-성취도 상관**: 시점별 r=0.37~0.47 (Cohen 기준 중간 강도)
4. **학습2(NCS v5.2) 종단 효과**: M1→M3 d_z=3.11 (3개 학습 단계 중 1위)
5. **이전 경험 격차**: L3 성취도 d=1.29 (5개 도메인 중 격차 최대)

---

## 3. Reviewer verdict 종합

### stats-reviewer (통계 방법론)
- **verdict**: conditional (blocker 0 / conditional 4)
- pass 4건: 검정 선택, Cronbach α + SD 병기, 30대 더미 구현, 종단 자기상관
- conditional 4건: 효과크기 CI, 상관 CI, 다중비교 보정, 표본 한계 정량성
- 즉시 수정 1건: caveats 연령 N 오타 → **v1.1 patch ①에서 해소**

### insight-reviewer (해석·HRD 의의)
- **v1 verdict**: conditional (blocker 1 / minor 5)
- **v1.1 patch 후 예상 verdict**: pass (blocker 해소)
- blocker 1건 (L3 권고 템플릿 동일) → **v1.1 patch ②에서 해소**
- 단정 어휘 minor → **v1.1 patch ③에서 해소**
- 연령 N 오기재 minor → **v1.1 patch ①에서 해소**

---

## 4. Step 3 caveats 3건 반영 확인

| Step 3 caveat | Step 4 반영 위치 | 상태 |
|---|---|---|
| age_group 30대 vs 그 외 더미 권고 | 섹션 2 표·섹션 5.1 표·집단 비교 전반 | ✅ 반영 (v1.1 patch ①로 N 표기 통일) |
| reverse 0개 acquiescence 한계 → α + 도메인 SD 병기 | 섹션 4.1·4.2 표 (M1·M2·M3 각 α 옆 SD 병기) | ✅ 반영 |
| R022 종단 회복 케이스 | 섹션 1 요약·섹션 7.3·JSON `r022_recovery_case` | ✅ 반영 (Step 5 인계 데이터 준비) |

---

## 5. v1.1 patch 적용 내역 (5건)

1. **연령대 N 통일** — 응답자 단위(N=24) 기준 (20대 미만=1, 40대=3, 50대 이상=3) — 종단 통계 비교 단위와 일치
2. **L3 권고 구체화** — 사전 코드 리뷰 / 페어 프로그래밍 / 모집 균형 3건 (L1·L2와 차별화)
3. **단정 어휘 완화** — 모든 큰 효과 인용에 "*해석 단서*: N=24 한계 / CI 폭 / 차기 재확인" 단서 동반
4. **상관 CI 추정 폭 명시** — N=24에서 r=0.40 근방 95% CI 약 [0.01, 0.69]
5. **patch 메타 박스** — 보고서 상단에 v1.1 patch 요약 3줄 추가

---

## 6. 미반영(보존) — 차기 사이클 또는 v2

| 항목 | 사유 |
|---|---|
| 효과크기 d_z 부트스트랩 95% CI | 통계 재산출 필요 |
| 다중비교 Bonferroni/FDR 보정 | 통계 재산출 필요. 본 보고서는 단일 가설별 해석으로 한정 명시 |
| Friedman post-hoc Wilcoxon paired | paired t-test 병행으로 종단 변화 신호 확인 가능 |

---

## 7. Gate 권고

**상태**: v1.1 patch 적용으로 insight-reviewer blocker 해소 + stats-reviewer 즉시 수정 1건 해소.

**결정**: **PASS**. 다만 사용자 지시(2026-05-19)에 따라 Step 5(visualization-analyst) 시각화 작업은 이번 범위에서 제외한다. 본 문서는 **시각화 직전 완료 상태**를 기록하는 Gate 산출물로 확정한다.

미반영 conditional 4건(통계 재산출 필요 항목)은 차기 차수 또는 별도 v2 사이클에서 처리. 발표 7분 산출(핵심 차트 3개)을 위한 데이터·인사이트는 v1.1 산출물로 충분.

---

## 8. Step 5 인계 사항 (보류)

JSON 경로(`_workspace/h2/04_stats_v1.json`) 내 주요 키:

1. **종단 성취도 학습단계별 추이** — `longitudinal.achievement.by_domain.*.means_by_month` (5도메인 × 3시점)
2. **만족도 도메인별 M1·M2·M3 비교** — `longitudinal.satisfaction.by_domain.*.means_by_month` (6도메인 × 3시점)
3. **R022 종단 회복 케이스** — `r022_recovery_case.satisfaction_by_month_domain` + `achievement_by_month_domain` (익명-A 라벨)
4. **이전 경험 격차 강조 차트** — `group_comparisons.achievement_prior_experience` (L3 d=1.29)
5. **시점별 만족도-성취도 산점도** — `correlations.by_month.*.satTotal_x_achTotal_r`

발표 7분 핵심 차트 3개 후보:
- 차트 ①: 학습 단계별 종단 성취도 추이 (L1·L2·L3 × M1·M2·M3 라인)
- 차트 ②: 만족도 도메인별 M1·M2·M3 비교 (6도메인 그룹 막대 또는 라인)
- 차트 ③: R022 종단 회복 케이스 라인 (개인 익명 사례)

---

## 9. 완료 범위

- Step 1 설문설계: 완료
- Step 2 더미데이터: 완료
- Step 3 전처리: 완료
- Step 4 통계: 완료 (v1.1 patch 적용, Gate PASS)
- Step 5 시각화: 제외/미실행

현재 상태는 **H2 Step 5 시작 직전**이다. 이후 시각화가 필요해질 경우 본 보고서의 8장 인계 사항을 입력으로 사용한다.
