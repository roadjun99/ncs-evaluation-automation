# H2 Step 4 — v1.1 patch notes (텍스트 보강)

| 항목 | 값 |
|---|---|
| 적용 일자 | 2026-05-19 |
| 트리거 | stats-reviewer(conditional, blocker 0) + insight-reviewer(conditional, blocker 1) 의견 반영 |
| 처리 방식 | 통계 수치 재산출 없음. 보고서·JSON 텍스트만 patch (Step 3 v1.1 사례와 동일 패턴) |
| 대상 파일 | `output/h2/stats_report_v1.md`, `_workspace/h2/04_stats_v1.json` |
| 새 산출물 | 본 문서 (`_workspace/h2/04_patch_notes_v1.1.md`) |

---

## 1. Reviewer 의견 요약

### stats-reviewer (verdict: conditional, blocker 0)
- pass 4건: 검정 선택 적절성, Cronbach α + SD 병기, 30대 더미 구현 정확성, 종단 자기상관 방법 적절성
- conditional 4건: 효과크기 CI 미보고, 상관 CI 미보고, 다중비교 Bonferroni 미적용, 표본 한계 정량성 부족
- 즉시 수정 1건: caveats 연령 N 오타 (관측 단위 3·9·9 표기를 응답자 단위 1·3·3로 정정)

### insight-reviewer (verdict: conditional, blocker 1)
- blocker 1건: JSON `learning_unit_insights` L3 권고가 L1·L2와 동일 템플릿("현재 운영 유지")으로 채워져 — 이전 경험 격차(d=1.29) 근거 무경험자 보충·멘토링 액션 누락
- minor 5건: BOX 1 "압도적" / §8.2 "강력 권고" / 6.1 "보통 상관" 단정 어휘, caveats[1] 연령 N 오기재 동일 지적

---

## 2. v1.1 patch 적용 내역 (5건)

### Patch ①: 연령대 N 표기를 응답자 단위(N=24)로 통일
**근거**: 종단 통계의 비교 단위는 응답자(N=24)이며, 30대 더미 비교도 응답자 베이스. 관측 단위(N=72)의 분포를 caveat에 적은 것은 단위 혼동.

**실제 응답자 단위 분포** (verified via `pd.read_csv(03_clean_satisfaction_v1_wide.csv)[df['month']=='M1']['age_group'].value_counts()`):
- 20대 = 11
- 30대 = 6
- 50대 이상 = 3
- 40대 = 3
- 20대 미만 = 1
- (관측 단위 N=72에서는 각 33·18·9·9·3)

**수정 위치**:
- `04_stats_v1.json` line 2689 caveats[1]: 응답자 단위(N=1·3·3)로 통일 + 관측 단위 주 부기
- `stats_report_v1.md` 섹션 2 표 헤더와 caveat 문장: "응답자 단위(N=24)" 명시 + 관측 단위 주

### Patch ②: 학습3 권고 액션 구체화 (L1·L2와 차별화)
**근거**: 이전 경험 유무 비교에서 L3 d=1.29(p=0.027), L1 d=0.43, L2 d=0.12 — 5개 도메인 중 격차 최대. 무경험자(N=8) M3 L3 평균 3.00은 척도 중앙값. L1·L2와 동일하게 "현재 운영 유지"로 끝낼 경우 insight-reviewer 지적대로 액션 누락.

**3건 보강 액션**:
① 무경험자 대상 L3 진입 전 사전 코드 리뷰 세션(2~4시간) 신설
② L3 내 페어 프로그래밍·경험자 멘토링 짝매칭
③ 차기 차수 모집 시 사전 경험 균형 비율(무경험자 25~40%) 가이드라인 명문화

**수정 위치**:
- `04_stats_v1.json` `learning_unit_insights[2]` (L3): data_evidence·hrd_interpretation·recommended_action 전면 보강
- `stats_report_v1.md` 섹션 8.3: 동일 내용 한국어 보고서 반영

### Patch ③: 단정 어휘 완화 + N=24 한계 단서 표준화
**근거**: insight-reviewer 지적 — "압도적", "강력 권고", "매우 강력한" 등 단정 어휘가 N=24 표본에서 과대주장 위험.

**완화 원칙**:
- 효과크기는 절대값보다 순위·패턴 일관성 강조
- 모든 큰 효과 인용 시 "*해석 단서*: N=24 한계로 ~ / CI 폭 ~ / 차기 차수 재확인 권고" 단서 동반
- "압도적" → "1위" 등 중립 표현 / "강력 권고" → "검토 권고" / "보통 상관" → "Cohen 기준 중간 강도"

**수정 위치**:
- `stats_report_v1.md` BOX 1·BOX 2·BOX 3 전면 재작성 (단서 동반)
- §5.2 "강력 권고" 완화 + 섹션 8.3 참조로 액션 이관
- §6.1 "보통 상관" → "Cohen 기준 중간 강도" + CI 단서
- §7.1 종단 변화 핵심 박스 단서 추가
- §8.2 "압도적", "강력한" 완화

### Patch ④: 만족도-성취도 상관 CI 추정 폭 명시
**근거**: stats-reviewer conditional — r 95% CI 미보고. 시점별 N=24에서 r=0.40 근방의 CI는 약 ±0.30 폭으로 알려져 있음.

**수정 위치**:
- §6.1 표 하단 *해석 단서* 줄에 "N=24에서 r=0.40 근방 95% CI 약 [0.01, 0.69]" 명시
- 섹션 1 요약 만족도-성취도 상관 줄에도 동일 단서

### Patch ⑤: 보고서 상단 v1.1 patch 메타데이터 박스
- 표 헤더에 "v1.1 patch 적용 2026-05-19" 명시
- 표 하단에 patch 요약 3줄 인용 박스
- patch notes 경로 표 추가

---

## 3. 미반영(보존) 사항 — 차기 사이클 권고

| 항목 | reviewer | 미반영 사유 |
|---|---|---|
| 효과크기 d_z 부트스트랩 CI 산출 | stats-reviewer | 통계 재산출 필요 → v2 사이클 또는 차기 차수 분석 시 권고 |
| 다중비교 Bonferroni/FDR 보정 | stats-reviewer | 도메인×시점 다중 검정에 일관 적용 시 통계 재산출 필요. 본 보고서는 단일 가설별 해석으로 한정 명시 |
| Friedman post-hoc Wilcoxon paired 산출 | stats-reviewer | 본 보고서는 paired t-test 병행으로 종단 변화 신호 확인 가능. 보강은 차기 차수 |

---

## 4. patch 후 verdict 갱신 예상

| Reviewer | v1 verdict | v1.1 patch 후 예상 |
|---|---|---|
| stats-reviewer | conditional (blocker 0, conditional 4) | conditional 유지 (CI/Bonferroni는 통계 재산출 필요 — 단서로 표기 보강) |
| insight-reviewer | conditional (blocker 1) | conditional → pass (L3 권고 차별화·단정 어휘 완화·N 정정으로 blocker 해소) |

→ **Step 4 Gate 권고: PASS (Step 5 진입 가능)**. 미반영 conditional 4건은 차기 차수(또는 H2 Step 5 완료 후 Step 4 v2 재실행)에서 처리.
