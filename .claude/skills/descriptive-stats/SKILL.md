---
name: descriptive-stats
description: 정제된 응답 데이터에 대한 기술통계(평균·중앙값·IQR·왜도)·신뢰도(Cronbach's α)·집단 비교(t-test/ANOVA + Cohen's d/η²)·상관(피어슨 r)을 표준 함수로 제공한다. 검정 선택 의사결정 트리와 한국어 해석 템플릿 포함. statistics-analyst와 stats-reviewer가 사용.
---

# descriptive-stats

## 기술통계 표준 함수

```python
import numpy as np
import pandas as pd
from scipy import stats

def describe_likert(series: pd.Series) -> dict:
    s = series.dropna()
    return {
        "n": int(len(s)),
        "mean": float(s.mean()),
        "median": float(s.median()),
        "sd": float(s.std(ddof=1)),
        "iqr": float(s.quantile(0.75) - s.quantile(0.25)),
        "skew": float(stats.skew(s)),
        "min": int(s.min()),
        "max": int(s.max()),
    }
```

보고 시 권장:
- 표본 ≥ 30 → 평균·SD 우선
- 표본 < 30 → 중앙값·IQR 우선, 평균·SD는 보조
- 왜도 |skew| > 1.0 → 비대칭 명시

## 신뢰도 — Cronbach's α

```python
def cronbach_alpha(df: pd.DataFrame) -> float:
    df = df.dropna()
    k = df.shape[1]
    if k < 2: return float("nan")
    item_var = df.var(axis=0, ddof=1).sum()
    total_var = df.sum(axis=1).var(ddof=1)
    return (k / (k - 1)) * (1 - item_var / total_var)
```

해석:
- α ≥ 0.9: 매우 높음 (문항 중복 검토)
- 0.7 ≤ α < 0.9: 양호
- 0.6 ≤ α < 0.7: 수용 가능 (해석 시 주의)
- α < 0.6: 신뢰도 부족 — 척도 재설계 권고

## 집단 비교 검정 의사결정 트리

```
1. 비교 집단 수?
   - 2개 → 2-3
   - 3개 이상 → 5
2. 표본 ≥ 30 (각 집단)?
   - YES → 3
   - NO → 4
3. 정규성(shapiro-wilk p > 0.05) & 등분산(levene p > 0.05)?
   - YES → 독립표본 t-test (scipy.stats.ttest_ind)
   - 정규성 OK, 등분산 NO → Welch's t-test (equal_var=False)
   - 정규성 NO → 4
4. Mann-Whitney U test (scipy.stats.mannwhitneyu)
5. 3집단 이상:
   - 정규성 OK → 일원 ANOVA (scipy.stats.f_oneway) + 사후검정 Tukey HSD
   - 정규성 NO → Kruskal-Wallis (scipy.stats.kruskal)
```

## 효과크기

### Cohen's d (2집단)
```python
def cohen_d(x, y):
    nx, ny = len(x), len(y)
    s_pooled = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1)) / (nx + ny - 2))
    return (np.mean(x) - np.mean(y)) / s_pooled if s_pooled else 0.0
```
해석: |d| < 0.2 무시할 만함, 0.2~0.5 작음, 0.5~0.8 중간, ≥ 0.8 큼

### η² (ANOVA)
```python
def eta_squared(f_stat, df_between, df_within):
    return (f_stat * df_between) / (f_stat * df_between + df_within)
```
해석: η² < 0.01 무시, 0.01~0.06 작음, 0.06~0.14 중간, ≥ 0.14 큼

## 상관 분석

```python
def pairwise_correlation(df: pd.DataFrame, method: str = "pearson") -> pd.DataFrame:
    return df.corr(method=method)

def correlation_with_p(x, y):
    r, p = stats.pearsonr(x, y)
    return {"r": r, "p": p,
            "interpretation": "강한 양의 상관" if r >= 0.5 else
                              "중간 양의 상관" if r >= 0.3 else
                              "약한 양의 상관" if r >= 0.1 else
                              "거의 무상관" if abs(r) < 0.1 else
                              "음의 상관"}
```

## 종단 비교 (학습 1→2→3)

동일 응답자(respondent_id) 매칭 후:
```python
def paired_test(pre, post):
    # 정규성 검정
    diff = np.array(post) - np.array(pre)
    if len(diff) >= 8 and stats.shapiro(diff).pvalue > 0.05:
        t, p = stats.ttest_rel(post, pre)
        return {"test": "paired t-test", "t": t, "p": p,
                "mean_diff": float(np.mean(diff))}
    else:
        w, p = stats.wilcoxon(post, pre)
        return {"test": "Wilcoxon signed-rank", "w": w, "p": p,
                "median_diff": float(np.median(diff))}
```

## 한국어 해석 템플릿

```python
TEMPLATES = {
    "t_test_sig": "{group1}(M={m1:.2f})과 {group2}(M={m2:.2f}) 간 평균 차이는 통계적으로 유의하며(t={t:.2f}, p={p:.3f}), 효과크기 Cohen's d={d:.2f}로 {effect_label} 수준입니다.",
    "t_test_ns": "{group1}(M={m1:.2f})과 {group2}(M={m2:.2f}) 간 평균 차이는 통계적으로 유의하지 않습니다(p={p:.3f}).",
    "alpha_good": "{scale} 척도의 신뢰도(Cronbach's α)는 {a:.2f}로 양호한 수준입니다.",
    "alpha_low": "{scale} 척도의 신뢰도(Cronbach's α)는 {a:.2f}로 낮아 해석에 주의가 필요합니다.",
    "corr": "{var1}와 {var2} 간 상관계수는 r={r:.2f}(p={p:.3f})로 {label}을 보입니다.",
    "longitudinal_up": "학습 {pre}→{post} 단계에서 {metric}이 평균 {diff:+.2f} 증가했으며, 통계적으로 {sig}합니다(p={p:.3f}).",
}
```

## 보고서 작성 규칙
- **p-value 단독 인용 금지** — 항상 효과크기 동반
- **표본 크기 명시** — 모든 통계량 옆 n 표기
- **실무적 의의** — 통계적 유의성 ≠ 교육적 의의, 의미 해석 분리 작성
- **검정 가정 위배 시** 비모수 검정 자동 전환 + 로그 명시
