---
name: dummy-data-generation
description: 설문 응답 더미 CSV 생성을 위한 분포 샘플링·결측·이상치 주입 표준. 시드 고정(seed=2026), 만족도 우편향 6:3:1, 성취도 상중하 2:5:3, 결측 5%, 이상치 5%, 만족도-성취도 양의 상관 r≈0.2~0.4. data-simulator가 사용.
---

# dummy-data-generation

## 재현 가능성 원칙
- **모든 난수 함수는 seed 명시.** 기본 `seed=2026`, 학습 단계별 오프셋(L1=2026, L2=2027, L3=2028)
- 생성된 CSV와 함께 `meta JSON`(seed, 분포 파라미터, 주입률) 동봉
- 동일 seed로 재실행 시 비트 단위 동일 결과 보장

## 분포 정책

### 만족도 (1~5 Likert)
- 목표 분포: `5점:4점:3점:2점:1점 ≈ 4:3:2:0.7:0.3` (≈ 묶음 6:3:1, 우편향)
- 평균 ≈ 4.0, 표준편차 ≈ 0.9
- 사용 함수: `numpy.random.choice(p=[0.03, 0.07, 0.2, 0.3, 0.4])`

### 성취도 (0~1 비율 또는 점수)
- 상중하 분포 ≈ 2:5:3 (상: ≥0.8, 중: 0.5~0.8, 하: <0.5)
- 정규 근사: `N(mu=0.65, sigma=0.18)`, 클리핑 [0, 1]
- 학습 단계 진행에 따라 평균 상승 권장 (L1=0.62, L2=0.66, L3=0.70)

### 자기효능감 (1~5 Likert)
- 만족도보다 약간 보수적: `5:4:3:2:1 ≈ 3:4:2:0.7:0.3`
- 평균 ≈ 3.8

## 만족도-성취도 상관 주입

```python
import numpy as np

def generate_correlated(n: int, target_r: float = 0.30, seed: int = 2026):
    rng = np.random.default_rng(seed)
    # 잠재 변수 u 생성
    u = rng.normal(size=n)
    eps1 = rng.normal(size=n)
    eps2 = rng.normal(size=n)
    z1 = target_r * u + np.sqrt(1 - target_r**2) * eps1
    z2 = target_r * u + np.sqrt(1 - target_r**2) * eps2
    # z1 → 만족도 1~5 (우편향)
    sat = np.clip(np.round(z1 * 0.9 + 4.0), 1, 5).astype(int)
    # z2 → 성취도 0~1
    ach = np.clip(z2 * 0.18 + 0.65, 0.0, 1.0)
    return sat, ach
```

목표 r 검증: 생성 후 `numpy.corrcoef(sat, ach)[0,1]`이 0.15~0.45 범위인지 확인.

## 결측 주입

### 비율
- 항목당 결측률 5% (의도된 무응답)
- 응답자당 결측 도메인 수가 3 이상이면 30% 응답자 제외 시뮬레이션 — `_dropped_in_preprocessing` 플래그

```python
def inject_missing(df, rate: float = 0.05, seed: int = 2026):
    rng = np.random.default_rng(seed + 100)
    for col in df.columns:
        if col in ("respondent_id", "learning_unit"): continue
        mask = rng.random(len(df)) < rate
        df.loc[mask, col] = np.nan
    return df
```

## 이상치 주입

### 비율 5%
- Likert: 값 범위 밖(0, 6) 주입 또는 동일 응답자가 모든 문항 동일값(불성실 응답 시뮬레이션)
- 성취도: 비현실 값(>1.0 또는 음수)

```python
def inject_outliers(df, rate: float = 0.05, seed: int = 2026):
    rng = np.random.default_rng(seed + 200)
    n_out = int(len(df) * rate)
    idx = rng.choice(len(df), n_out, replace=False)
    likert_cols = [c for c in df.columns if c.startswith(("SS-", "AC-"))]
    for i in idx:
        # 불성실 패턴: 한 응답자 모든 문항 동일값
        df.loc[df.index[i], likert_cols] = rng.choice([1, 5])
    return df
```

## 인구통계 분포

| 변수 | 분포 |
|------|------|
| gender | 남:여 ≈ 6:4 |
| age | 20대 30%, 30대 50%, 40대 이상 20% |
| prior_experience | 있음 40%, 없음 60% |

## CSV 출력 컬럼 표준
```
respondent_id, learning_unit, gender, age, prior_experience,
SS-001 ... SS-NNN,        # 만족도
AC-L{N}-001 ... AC-L{N}-NNN, # 자기효능감
achievement_score          # 성취도(0~1)
```

## meta JSON 동봉
```json
{
  "seed": 2026,
  "n": 30,
  "learning_unit": "학습1",
  "distributions": {
    "satisfaction": {"p": [0.03, 0.07, 0.2, 0.3, 0.4]},
    "achievement": {"mu": 0.62, "sigma": 0.18},
    "target_correlation": 0.30,
    "actual_correlation": 0.34
  },
  "injection": {"missing_rate": 0.05, "outlier_rate": 0.05}
}
```
