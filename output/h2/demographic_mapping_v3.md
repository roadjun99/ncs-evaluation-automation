# 인구통계 문항 매핑표 v3

- **Mapping ID:** `DM-MAPPING-26S-v3`
- **목적:** 설문 설계의 인구통계 문항 ID(SAT-9.x / ACH-DM.x)와 더미 CSV의 응답자 메타 칼럼을 1:1로 연결하여 통계 분석 단계에서 ID 추적성 유지.
- **수집 정책:** M1 1회 수집 → M2·M3 응답자 ID 매칭으로 재사용(종단 데이터 공간 절약).

---

## A. 만족도 설문 (SV-SATISFACTION-26S, indicator_no 9)

| 문항 ID | 질문 | CSV 칼럼 | 선택지 |
|---------|------|----------|--------|
| **SAT-9.1** | 연령대 | `age_group` | 20대 미만 / 20대 / 30대 / 40대 / 50대 이상 |
| **SAT-9.2** | 성별 | `gender` | 남성 / 여성 / 응답하지 않음 |
| **SAT-9.3** | 최종학력 | `education` | 고졸 이하 / 전문대졸 / 대졸 / 대학원 이상 |
| **SAT-9.4** | 사전 프로그래밍 경험 | `prior_experience` | 없음 / 6개월 미만 / 6개월~2년 / 2년 이상 |

## B. 성취도 평가 (SV-ACHIEVEMENT-26S, indicator_no 7)

| 문항 ID | 질문 | CSV 칼럼 | 선택지 |
|---------|------|----------|--------|
| **ACH-DM.1** | 연령대 | `age_group` | 20대 미만 / 20대 / 30대 / 40대 / 50대 이상 |
| **ACH-DM.2** | 성별 | `gender` | 남성 / 여성 / 응답하지 않음 |
| **ACH-DM.3** | 최종학력 | `education` | 고졸 이하 / 전문대졸 / 대졸 / 대학원 이상 |
| **ACH-DM.4** | 사전 프로그래밍 경험 | `prior_experience` | 없음 / 6개월 미만 / 6개월~2년 / 2년 이상 |

---

## C. 분석 단계 사용법

```python
import pandas as pd
sat = pd.read_csv("_workspace/h2/02_dummy_satisfaction_v3.csv")
# SAT-9.1 응답 분포 = age_group 분포
sat["age_group"].value_counts()
# 동일 응답자의 만족도·성취도 인구통계 결합
ach = pd.read_csv("_workspace/h2/02_dummy_achievement_v3.csv")
merged = sat.merge(ach, on=["respondent_id", "month"], suffixes=("_sat", "_ach"))
```

**중요:** SAT-9.x와 ACH-DM.x는 같은 응답자의 동일 속성을 가리키므로 `csv_column`이 일치. 두 CSV 결합 시 `respondent_id` 기준 join 가능.
