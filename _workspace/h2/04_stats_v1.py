# -*- coding: utf-8 -*-
"""
H2 Step 4 - Statistics Analysis v1
Producer: statistics-analyst
Input  : _workspace/h2/03_clean_*_v1_wide.csv
Output : _workspace/h2/04_stats_v1.json
"""

import json
import math
from pathlib import Path
from datetime import date

import numpy as np
import pandas as pd
from scipy import stats

# ---------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------
BASE = Path(
    r"C:\Users\길준균\Desktop\3-1학기\직능개훈\수업중활동_직능개훈\팀프로젝트_직능개훈"
)
WS = BASE / "_workspace" / "h2"
SAT_CSV = WS / "03_clean_satisfaction_v1_wide.csv"
ACH_CSV = WS / "03_clean_achievement_v1_wide.csv"
OUT_JSON = WS / "04_stats_v1.json"

MONTHS = ["M1", "M2", "M3"]

SAT_DOMAINS = {
    "dom1_수업진행": ["SAT-1.1", "SAT-1.2", "SAT-1.3"],
    "dom2_교재자료": ["SAT-2.1", "SAT-2.2", "SAT-2.3"],
    "dom3_강사역량": ["SAT-3.1", "SAT-3.2", "SAT-3.3"],
    "dom4_시설환경": ["SAT-4.1", "SAT-4.2", "SAT-4.3"],
    "dom5_운영지원": ["SAT-5.1", "SAT-5.2", "SAT-5.3"],
    "dom6_종합만족": ["SAT-6.1", "SAT-6.2", "SAT-6.3"],
}
SAT_DOMAIN_AVG_COL = {
    "dom1_수업진행": "SAT_dom1_avg",
    "dom2_교재자료": "SAT_dom2_avg",
    "dom3_강사역량": "SAT_dom3_avg",
    "dom4_시설환경": "SAT_dom4_avg",
    "dom5_운영지원": "SAT_dom5_avg",
    "dom6_종합만족": "SAT_dom6_avg",
}

ACH_DOMAINS = {
    "L1_NCS_v5.1": ["ACH-L1.1", "ACH-L1.2", "ACH-L1.3"],
    "L2_NCS_v5.2": ["ACH-L2.1", "ACH-L2.2", "ACH-L2.3"],
    "L3_NCS_v5.3": ["ACH-L3.1", "ACH-L3.2", "ACH-L3.3"],
    "INT_통합실습": ["ACH-INT.1", "ACH-INT.2"],
    "EV_평가능력": ["ACH-EV.1", "ACH-EV.2", "ACH-EV.3"],
}
ACH_DOMAIN_AVG_COL = {
    "L1_NCS_v5.1": "ACH_L1_avg",
    "L2_NCS_v5.2": "ACH_L2_avg",
    "L3_NCS_v5.3": "ACH_L3_avg",
    "INT_통합실습": "ACH_INT_avg",
    "EV_평가능력": "ACH_EV_avg",
}

LIKERT_VERBAL = {
    1: "매우 부정/매우 미숙",
    2: "부정/미숙",
    3: "보통",
    4: "긍정/숙련",
    5: "매우 긍정/매우 숙련",
}


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def round_safe(x, n=4):
    if x is None:
        return None
    if isinstance(x, (int, np.integer)):
        return int(x)
    try:
        if math.isnan(x) or math.isinf(x):
            return None
    except (TypeError, ValueError):
        pass
    return round(float(x), n)


def cronbach_alpha(df_items: pd.DataFrame):
    """Standardized Cronbach's alpha from item DataFrame (rows=subjects)."""
    df = df_items.dropna()
    k = df.shape[1]
    n = df.shape[0]
    if n < 3 or k < 2:
        return None, n, k
    item_vars = df.var(axis=0, ddof=1)
    total_var = df.sum(axis=1).var(ddof=1)
    if total_var == 0:
        return None, n, k
    alpha = (k / (k - 1)) * (1 - item_vars.sum() / total_var)
    return float(alpha), n, k


def cohens_d(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        return None
    sx2, sy2 = x.var(ddof=1), y.var(ddof=1)
    pooled = math.sqrt(((nx - 1) * sx2 + (ny - 1) * sy2) / (nx + ny - 2))
    if pooled == 0:
        return None
    return (x.mean() - y.mean()) / pooled


def eta_squared_oneway(*groups):
    """One-way ANOVA eta-squared from group arrays."""
    groups = [np.asarray(g, dtype=float) for g in groups if len(g) >= 1]
    grand = np.concatenate(groups)
    ss_total = ((grand - grand.mean()) ** 2).sum()
    ss_between = sum(len(g) * (g.mean() - grand.mean()) ** 2 for g in groups)
    if ss_total == 0:
        return None
    return ss_between / ss_total


def paired_test(a, b):
    """Return paired t-test + effect size (Cohen's d_z) using complete pairs."""
    pair = pd.DataFrame({"a": a, "b": b}).dropna()
    if len(pair) < 3:
        return {
            "n_pairs": len(pair),
            "t": None,
            "p": None,
            "cohen_dz": None,
            "mean_diff": None,
            "ci95_diff": None,
            "note": "n<3",
        }
    diff = pair["b"] - pair["a"]
    t, p = stats.ttest_rel(pair["b"], pair["a"])
    sd_diff = diff.std(ddof=1)
    dz = diff.mean() / sd_diff if sd_diff else None
    se = sd_diff / math.sqrt(len(diff)) if sd_diff else None
    ci = (
        (diff.mean() - 1.96 * se, diff.mean() + 1.96 * se) if se is not None else (None, None)
    )
    return {
        "n_pairs": int(len(pair)),
        "t": round_safe(t),
        "p": round_safe(p),
        "cohen_dz": round_safe(dz),
        "mean_diff": round_safe(diff.mean()),
        "ci95_diff": [round_safe(ci[0]), round_safe(ci[1])],
    }


def interpret_d(d):
    if d is None:
        return "산출불가"
    ad = abs(d)
    if ad < 0.2:
        return "효과 미미"
    if ad < 0.5:
        return "작은 효과"
    if ad < 0.8:
        return "중간 효과"
    return "큰 효과"


def interpret_alpha(a):
    if a is None:
        return "산출불가"
    if a < 0.5:
        return "신뢰도 매우 낮음"
    if a < 0.6:
        return "신뢰도 낮음(경고)"
    if a < 0.7:
        return "신뢰도 다소 낮음"
    if a < 0.8:
        return "신뢰도 양호"
    if a < 0.9:
        return "신뢰도 우수"
    return "신뢰도 매우 우수(공선성 점검 권고)"


def interpret_likert_mean(m):
    if m is None:
        return "산출불가"
    if m < 2.5:
        return "부정 우세"
    if m < 3.5:
        return "보통/혼재"
    if m < 4.2:
        return "긍정 우세"
    return "매우 긍정"


def interpret_r(r):
    if r is None:
        return "산출불가"
    ar = abs(r)
    if ar < 0.1:
        return "상관 없음"
    if ar < 0.3:
        return "약한 상관"
    if ar < 0.5:
        return "보통 상관"
    if ar < 0.7:
        return "강한 상관"
    return "매우 강한 상관"


# ---------------------------------------------------------------------
# A. Descriptive
# ---------------------------------------------------------------------
def descriptive_block(df, domain_map, domain_avg_col, label):
    out = {"label": label, "by_month": {}, "by_item": {}, "by_domain_overall": {}}
    # 도메인별 종합(모든 시점 풀링)
    for dname, avg_col in domain_avg_col.items():
        s = df[avg_col].dropna()
        out["by_domain_overall"][dname] = {
            "n": int(len(s)),
            "mean": round_safe(s.mean()),
            "sd": round_safe(s.std(ddof=1)),
            "median": round_safe(s.median()),
            "iqr": [round_safe(s.quantile(0.25)), round_safe(s.quantile(0.75))],
            "skew": round_safe(stats.skew(s)) if len(s) >= 3 else None,
            "interpretation": interpret_likert_mean(s.mean()),
        }
    # 시점별
    for m in MONTHS:
        sub = df[df["month"] == m]
        month_block = {"n_respondents": int(sub["respondent_id"].nunique())}
        # 도메인별
        dom_block = {}
        for dname, avg_col in domain_avg_col.items():
            s = sub[avg_col].dropna()
            dom_block[dname] = {
                "n": int(len(s)),
                "mean": round_safe(s.mean()),
                "sd": round_safe(s.std(ddof=1)),
                "median": round_safe(s.median()),
                "skew": round_safe(stats.skew(s)) if len(s) >= 3 else None,
                "interpretation": interpret_likert_mean(s.mean()),
            }
        month_block["domains"] = dom_block
        out["by_month"][m] = month_block
    # 항목별
    all_items = [it for items in domain_map.values() for it in items]
    for it in all_items:
        s = df[it].dropna()
        dist = s.value_counts(normalize=True).sort_index().to_dict()
        out["by_item"][it] = {
            "n": int(len(s)),
            "n_missing": int(df[it].isna().sum()),
            "mean": round_safe(s.mean()),
            "sd": round_safe(s.std(ddof=1)),
            "distribution_pct": {str(int(k)): round_safe(v * 100, 1) for k, v in dist.items()},
        }
    return out


def demographic_freq(df):
    cols = ["age_group", "gender", "education", "prior_experience"]
    # 동일 응답자가 M1·M2·M3 3회 반복되므로 unique respondent_id 기준 1회 카운트
    unique_df = df.drop_duplicates(subset="respondent_id")
    out = {"n_unique_respondents": int(unique_df["respondent_id"].nunique())}
    for c in cols:
        vc = unique_df[c].value_counts(dropna=False)
        out[c] = {str(k): int(v) for k, v in vc.items()}
    return out


# ---------------------------------------------------------------------
# B. Reliability (Cronbach alpha) per domain per month
# ---------------------------------------------------------------------
def reliability_block(df, domain_map, label):
    out = {"label": label, "by_month_domain": {}, "warnings": []}
    for m in MONTHS:
        sub = df[df["month"] == m]
        month_out = {}
        for dname, items in domain_map.items():
            item_df = sub[items].copy().astype(float)
            alpha, n, k = cronbach_alpha(item_df)
            sd_pooled = (
                round_safe(item_df.stack().std(ddof=1))
                if not item_df.dropna().empty
                else None
            )
            entry = {
                "alpha": round_safe(alpha, 3),
                "n_subjects": int(n),
                "k_items": int(k),
                "domain_pooled_sd": sd_pooled,
                "interpretation": interpret_alpha(alpha),
            }
            month_out[dname] = entry
            if alpha is not None and alpha < 0.6:
                out["warnings"].append(
                    {
                        "month": m,
                        "domain": dname,
                        "alpha": round_safe(alpha, 3),
                        "note": "α<0.6 경고: 항목 내적 일관성 부족 가능성",
                    }
                )
        out["by_month_domain"][m] = month_out
    return out


# ---------------------------------------------------------------------
# C. Group comparison: 30대 vs 그 외 (caveat 권고 옵션 b)
# ---------------------------------------------------------------------
def group_compare_30s_vs_others(df, domain_avg_col, label):
    out = {"label": label, "policy": "30대(N=6) vs 그 외(N=18) 더미화 (caveat 권고 옵션 b)", "by_domain": []}
    # respondent_id 기준 unique 인구통계 + M3 시점 도메인 평균(최종 학습 시점)
    sub_m3 = df[df["month"] == "M3"].copy()
    sub_m3["is_30s"] = (sub_m3["age_group"] == "30대").astype(int)
    n30 = int((sub_m3["is_30s"] == 1).sum())
    n_other = int((sub_m3["is_30s"] == 0).sum())
    out["n_30s"] = n30
    out["n_others"] = n_other
    for dname, avg_col in domain_avg_col.items():
        g1 = sub_m3.loc[sub_m3["is_30s"] == 1, avg_col].dropna().values
        g0 = sub_m3.loc[sub_m3["is_30s"] == 0, avg_col].dropna().values
        if len(g1) < 2 or len(g0) < 2:
            out["by_domain"].append({"domain": dname, "note": "표본 부족", "n_30s": len(g1), "n_others": len(g0)})
            continue
        # Levene 등분산 가정 점검
        try:
            lev_stat, lev_p = stats.levene(g1, g0, center="median")
        except Exception:
            lev_stat, lev_p = None, None
        equal_var = (lev_p is None) or (lev_p > 0.05)
        try:
            t, p = stats.ttest_ind(g1, g0, equal_var=equal_var)
            test_used = "Student t-test" if equal_var else "Welch t-test"
        except Exception:
            t, p = None, None
            test_used = "fail"
        # 정규성(Shapiro) → 위배 시 Mann-Whitney 병행
        mw_stat, mw_p = None, None
        try:
            _, sp1 = stats.shapiro(g1) if len(g1) >= 3 else (None, 1.0)
            _, sp0 = stats.shapiro(g0) if len(g0) >= 3 else (None, 1.0)
            if (sp1 is not None and sp1 < 0.05) or (sp0 is not None and sp0 < 0.05):
                mw_stat, mw_p = stats.mannwhitneyu(g1, g0, alternative="two-sided")
        except Exception:
            pass
        d = cohens_d(g1, g0)
        out["by_domain"].append(
            {
                "domain": dname,
                "n_30s": int(len(g1)),
                "n_others": int(len(g0)),
                "mean_30s": round_safe(np.mean(g1)),
                "mean_others": round_safe(np.mean(g0)),
                "sd_30s": round_safe(np.std(g1, ddof=1)),
                "sd_others": round_safe(np.std(g0, ddof=1)),
                "t": round_safe(t),
                "p": round_safe(p),
                "test_used": test_used,
                "levene_p": round_safe(lev_p),
                "cohen_d": round_safe(d),
                "effect_size_interpretation": interpret_d(d),
                "mw_u": round_safe(mw_stat),
                "mw_p": round_safe(mw_p),
                "interpretation": (
                    f"30대 평균 {round_safe(np.mean(g1),2)} vs 그 외 {round_safe(np.mean(g0),2)}, "
                    f"Cohen's d={round_safe(d,2)} ({interpret_d(d)}); "
                    f"p={round_safe(p,3)} — N={n30}+{n_other}로 검정력 한계 유의."
                ),
            }
        )
    return out


def group_compare_prior_experience(df, domain_avg_col, label):
    """이전경험 유무(없음 vs 있음) 비교 (보조 분석)"""
    sub_m3 = df[df["month"] == "M3"].copy()
    sub_m3["has_exp"] = (sub_m3["prior_experience"] != "없음").astype(int)
    out = {"label": label, "policy": "이전 경험 없음 vs 있음 더미", "by_domain": []}
    out["n_exp"] = int((sub_m3["has_exp"] == 1).sum())
    out["n_noexp"] = int((sub_m3["has_exp"] == 0).sum())
    for dname, avg_col in domain_avg_col.items():
        g1 = sub_m3.loc[sub_m3["has_exp"] == 1, avg_col].dropna().values
        g0 = sub_m3.loc[sub_m3["has_exp"] == 0, avg_col].dropna().values
        if len(g1) < 2 or len(g0) < 2:
            out["by_domain"].append({"domain": dname, "note": "표본 부족"})
            continue
        try:
            t, p = stats.ttest_ind(g1, g0, equal_var=False)
        except Exception:
            t, p = None, None
        d = cohens_d(g1, g0)
        out["by_domain"].append(
            {
                "domain": dname,
                "n_exp": int(len(g1)),
                "n_noexp": int(len(g0)),
                "mean_exp": round_safe(np.mean(g1)),
                "mean_noexp": round_safe(np.mean(g0)),
                "t": round_safe(t),
                "p": round_safe(p),
                "cohen_d": round_safe(d),
                "effect_size_interpretation": interpret_d(d),
            }
        )
    return out


# ---------------------------------------------------------------------
# D. Correlation
# ---------------------------------------------------------------------
def correlation_block(sat_df, ach_df):
    """만족도-성취도 도메인 평균간 상관, 시점별 + 종합"""
    out = {"by_month": {}, "pooled": None, "autocorrelation": {}}
    # 도메인 평균 결합 (respondent_id × month)
    sat_cols = list(SAT_DOMAIN_AVG_COL.values())
    ach_cols = list(ACH_DOMAIN_AVG_COL.values())
    sat_sub = sat_df[["respondent_id", "month"] + sat_cols]
    ach_sub = ach_df[["respondent_id", "month"] + ach_cols]
    merged = pd.merge(sat_sub, ach_sub, on=["respondent_id", "month"], how="inner")

    # 종합점수 (도메인 평균의 평균)
    merged["SAT_total"] = merged[sat_cols].mean(axis=1)
    merged["ACH_total"] = merged[ach_cols].mean(axis=1)

    # 시점별 상관
    for m in MONTHS:
        sub = merged[merged["month"] == m]
        n = len(sub)
        if n < 3:
            out["by_month"][m] = {"n": n, "note": "표본 부족"}
            continue
        r, p = stats.pearsonr(sub["SAT_total"], sub["ACH_total"])
        # 도메인 간 상관 행렬 (만족도6 × 성취도5)
        matrix = {}
        for sc in sat_cols:
            matrix[sc] = {}
            for ac in ach_cols:
                if sub[sc].std() == 0 or sub[ac].std() == 0:
                    matrix[sc][ac] = None
                    continue
                rr, pp = stats.pearsonr(sub[sc], sub[ac])
                matrix[sc][ac] = {"r": round_safe(rr, 3), "p": round_safe(pp, 3)}
        out["by_month"][m] = {
            "n": int(n),
            "satTotal_x_achTotal_r": round_safe(r, 3),
            "satTotal_x_achTotal_p": round_safe(p, 3),
            "interpretation": interpret_r(r),
            "matrix_satDomain_x_achDomain": matrix,
        }

    # 풀링
    if len(merged) >= 3:
        r, p = stats.pearsonr(merged["SAT_total"], merged["ACH_total"])
        out["pooled"] = {
            "n": int(len(merged)),
            "satTotal_x_achTotal_r": round_safe(r, 3),
            "satTotal_x_achTotal_p": round_safe(p, 3),
            "interpretation": interpret_r(r),
            "note": "동일 응답자 반복 측정 풀링 → 독립성 위배 가능 (참고용)",
        }

    # 종단 자기상관 — SAT_total
    for var, name in [("SAT_total", "satisfaction"), ("ACH_total", "achievement")]:
        wide = merged.pivot(index="respondent_id", columns="month", values=var)
        ac = {}
        for a, b in [("M1", "M2"), ("M2", "M3"), ("M1", "M3")]:
            pair = wide[[a, b]].dropna()
            if len(pair) >= 3:
                r, p = stats.pearsonr(pair[a], pair[b])
                ac[f"{a}_{b}"] = {
                    "n": int(len(pair)),
                    "r": round_safe(r, 3),
                    "p": round_safe(p, 3),
                    "interpretation": interpret_r(r),
                }
            else:
                ac[f"{a}_{b}"] = {"n": len(pair), "note": "표본 부족"}
        out["autocorrelation"][name] = ac
    return out


# ---------------------------------------------------------------------
# E. Longitudinal
# ---------------------------------------------------------------------
def longitudinal_block(df, domain_avg_col, label):
    out = {"label": label, "by_domain": {}}
    for dname, avg_col in domain_avg_col.items():
        wide = df.pivot(index="respondent_id", columns="month", values=avg_col)
        means = {m: round_safe(wide[m].mean()) for m in MONTHS if m in wide.columns}
        sds = {m: round_safe(wide[m].std(ddof=1)) for m in MONTHS if m in wide.columns}
        paired = {
            "M1_to_M2": paired_test(wide["M1"], wide["M2"]) if {"M1", "M2"} <= set(wide.columns) else None,
            "M2_to_M3": paired_test(wide["M2"], wide["M3"]) if {"M2", "M3"} <= set(wide.columns) else None,
            "M1_to_M3": paired_test(wide["M1"], wide["M3"]) if {"M1", "M3"} <= set(wide.columns) else None,
        }
        # 반복측정 일원분산 (간이) — Friedman 비모수도 병행
        complete = wide[MONTHS].dropna()
        rm_eta = None
        friedman_p = None
        if len(complete) >= 3:
            try:
                f_stat, f_p = stats.friedmanchisquare(complete["M1"], complete["M2"], complete["M3"])
                friedman_p = round_safe(f_p, 3)
            except Exception:
                pass
            try:
                eta = eta_squared_oneway(complete["M1"].values, complete["M2"].values, complete["M3"].values)
                rm_eta = round_safe(eta, 3)
            except Exception:
                pass
        out["by_domain"][dname] = {
            "means_by_month": means,
            "sds_by_month": sds,
            "paired_tests": paired,
            "friedman_p": friedman_p,
            "eta_squared_pseudo_oneway": rm_eta,
            "trend": describe_trend(means),
        }
    return out


def describe_trend(means):
    vals = [means.get(m) for m in MONTHS]
    if any(v is None for v in vals):
        return "산출불가"
    diff_12 = vals[1] - vals[0]
    diff_23 = vals[2] - vals[1]
    diff_13 = vals[2] - vals[0]
    if abs(diff_13) < 0.05:
        return "평탄"
    if diff_12 > 0 and diff_23 > 0:
        return "단조 상승"
    if diff_12 < 0 and diff_23 < 0:
        return "단조 하락"
    if diff_12 > 0 and diff_23 < 0:
        return "역U(M2 정점 후 하락)"
    if diff_12 < 0 and diff_23 > 0:
        return "U자(M2 저점 후 회복)"
    return "혼재"


# ---------------------------------------------------------------------
# R022 종단 회복 케이스 추출
# ---------------------------------------------------------------------
def r022_extract(sat_df, ach_df):
    sat_sub = sat_df[sat_df["respondent_id"] == "R022"].copy()
    ach_sub = ach_df[ach_df["respondent_id"] == "R022"].copy()
    out = {
        "respondent_id": "R022",
        "anonymized_label": "익명-A (학습 부진→회복 사례)",
        "satisfaction_by_month_domain": {},
        "achievement_by_month_domain": {},
        "narrative": (
            "R022(익명-A)는 M1·M2 시점에서 만족도 row_mean이 IQR 하단 밖(1.22, 1.33)으로 "
            "이상치 플래그가 발생했으나, M3에 정상 수준으로 회복한 종단 회복 케이스. "
            "발표 시 학습 부진 → 강사·기관 개입 효과 사례로 활용 가능."
        ),
    }
    for m in MONTHS:
        srow = sat_sub[sat_sub["month"] == m]
        arow = ach_sub[ach_sub["month"] == m]
        if not srow.empty:
            out["satisfaction_by_month_domain"][m] = {
                dname: round_safe(srow.iloc[0][avg_col])
                for dname, avg_col in SAT_DOMAIN_AVG_COL.items()
            }
            out["satisfaction_by_month_domain"][m]["row_mean"] = round_safe(
                srow.iloc[0][list(SAT_DOMAIN_AVG_COL.values())].mean()
            )
        if not arow.empty:
            out["achievement_by_month_domain"][m] = {
                dname: round_safe(arow.iloc[0][avg_col])
                for dname, avg_col in ACH_DOMAIN_AVG_COL.items()
            }
            out["achievement_by_month_domain"][m]["row_mean"] = round_safe(
                arow.iloc[0][list(ACH_DOMAIN_AVG_COL.values())].mean()
            )
    return out


# ---------------------------------------------------------------------
# F. 학습 단계별 인사이트
# ---------------------------------------------------------------------
def learning_unit_insights(longitudinal_ach):
    """ACH_L1/L2/L3에 대한 HRD 실무 인사이트 생성."""
    out = []
    mapping = {
        "L1_NCS_v5.1": ("학습1 (NCS 능력단위 2001020231_23v5.1)", "프로그래밍 기초 — 1개월차 중점"),
        "L2_NCS_v5.2": ("학습2 (NCS 능력단위 2001020231_23v5.2)", "응용·중급 — 2개월차 중점"),
        "L3_NCS_v5.3": ("학습3 (NCS 능력단위 2001020231_23v5.3)", "심화·통합 — 3개월차 중점"),
    }
    for dname, (title, scope) in mapping.items():
        block = longitudinal_ach["by_domain"].get(dname)
        if not block:
            continue
        means = block["means_by_month"]
        trend = block["trend"]
        m13 = block["paired_tests"]["M1_to_M3"]
        eta = block["eta_squared_pseudo_oneway"]
        # HRD 해석 생성
        if m13 and m13.get("cohen_dz") is not None:
            dz = m13["cohen_dz"]
            sign = "향상" if dz > 0 else "저하"
            mag = interpret_d(dz)
        else:
            sign, mag, dz = "산출불가", "산출불가", None
        # 데이터 근거
        evidence = (
            f"M1={means.get('M1')} → M2={means.get('M2')} → M3={means.get('M3')} "
            f"(추이={trend}, M1→M3 d_z={dz}, η²(유사)={eta}, Friedman p={block['friedman_p']})"
        )
        # HRD 해석
        if trend == "단조 상승":
            hrd = (
                f"{title}은 시점이 진행될수록 평균이 단조 상승했으며 M1→M3 효과크기 d_z={dz}({mag}). "
                "훈련 설계의 누적 효과가 작동하고 있음을 시사."
            )
        elif trend == "U자(M2 저점 후 회복)":
            hrd = (
                f"{title}은 M2에서 일시적 저점을 보였다가 M3에 회복. "
                "중간 시점의 난이도 급상승 또는 학습자 피로 가능성 → 2개월차 콘텐츠 점검 필요."
            )
        elif trend == "역U(M2 정점 후 하락)":
            hrd = (
                f"{title}은 M2 정점 후 M3 하락 — 후반 학습 부담 또는 평가 난이도 격차 의심. "
                "심화 단계 스캐폴딩 부족 가능성."
            )
        elif trend == "단조 하락":
            hrd = (
                f"{title}은 단조 하락 — 즉시 개입 필요. 학습자 자기효능감·강사 피드백 점검."
            )
        else:
            hrd = f"{title}의 변화는 {trend}으로 뚜렷한 방향성 없음."

        # 권고
        if dz is not None and dz >= 0.5:
            action = "현재 운영 유지. 차수 표준 운영 케이스로 활용 가능."
        elif dz is not None and 0.2 <= dz < 0.5:
            action = "효과는 있으나 작음. 항목 수준 분포 점검 후 보조 학습 자료 추가 검토."
        elif dz is not None and dz < 0.2:
            action = "효과 미미. 차수 운영 전면 점검 — 강사 코칭·진도 조정·LMS 보강 권고."
        else:
            action = "검정 불가. 표본 확보 후 재분석."

        out.append(
            {
                "learning_unit": title,
                "scope": scope,
                "data_evidence": evidence,
                "hrd_interpretation": hrd,
                "recommended_action": action,
                "raw": {
                    "trend": trend,
                    "M1_to_M3_dz": dz,
                    "eta2_pseudo": eta,
                    "friedman_p": block["friedman_p"],
                    "means_by_month": means,
                },
            }
        )
    return out


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------
def main():
    sat_df = pd.read_csv(SAT_CSV, encoding="utf-8-sig")
    ach_df = pd.read_csv(ACH_CSV, encoding="utf-8-sig")

    result = {
        "produced_at": str(date.today()),
        "produced_by": "statistics-analyst (H2 Step 4 Producer v1)",
        "inputs": {"satisfaction": str(SAT_CSV), "achievement": str(ACH_CSV)},
        "constants": {
            "months": MONTHS,
            "sat_domains": SAT_DOMAINS,
            "ach_domains": ACH_DOMAINS,
            "likert_verbal": LIKERT_VERBAL,
        },
        "sample": {
            "n_satisfaction_rows": int(len(sat_df)),
            "n_achievement_rows": int(len(ach_df)),
            "n_unique_respondents_sat": int(sat_df["respondent_id"].nunique()),
            "n_unique_respondents_ach": int(ach_df["respondent_id"].nunique()),
        },
        "demographics": demographic_freq(sat_df),
        "descriptive": {
            "satisfaction": descriptive_block(sat_df, SAT_DOMAINS, SAT_DOMAIN_AVG_COL, "만족도"),
            "achievement": descriptive_block(ach_df, ACH_DOMAINS, ACH_DOMAIN_AVG_COL, "성취도"),
        },
        "reliability": {
            "satisfaction": reliability_block(sat_df, SAT_DOMAINS, "만족도"),
            "achievement": reliability_block(ach_df, ACH_DOMAINS, "성취도"),
        },
        "group_comparisons": {
            "satisfaction_30s_vs_others": group_compare_30s_vs_others(
                sat_df, SAT_DOMAIN_AVG_COL, "만족도"
            ),
            "achievement_30s_vs_others": group_compare_30s_vs_others(
                ach_df, ACH_DOMAIN_AVG_COL, "성취도"
            ),
            "satisfaction_prior_experience": group_compare_prior_experience(
                sat_df, SAT_DOMAIN_AVG_COL, "만족도"
            ),
            "achievement_prior_experience": group_compare_prior_experience(
                ach_df, ACH_DOMAIN_AVG_COL, "성취도"
            ),
        },
        "correlations": correlation_block(sat_df, ach_df),
        "longitudinal": {
            "satisfaction": longitudinal_block(sat_df, SAT_DOMAIN_AVG_COL, "만족도"),
            "achievement": longitudinal_block(ach_df, ACH_DOMAIN_AVG_COL, "성취도"),
        },
        "r022_recovery_case": r022_extract(sat_df, ach_df),
        "caveats": [
            "N=24(시점당) → 검정력(power) 낮음. p값 단독 의존 금지, 효과크기·신뢰구간과 함께 해석.",
            "30대(N=6) vs 그 외(N=18) 더미는 caveat 옵션 (b) 채택 결과로, '20대 미만'(N=3)·'40대'(N=9)·'50대 이상'(N=9) 미세 비교는 보류.",
            "H2 만족도 18문항 모두 정문항 → acquiescence 검출 불가. Cronbach α 해석 시 domain_pooled_sd 동반 확인 필요.",
            "R022(익명-A) M1·M2 이상치 보존 상태로 통계 산출 — 종단 회복 케이스 가치 보존. 민감도 분석은 Step 5 시각화 시 별도 확인.",
            "동일 응답자 3시점 반복 측정 풀링 상관은 독립성 위배 가능 → 시점별 상관을 우선 해석.",
            "Friedman 비모수 + paired t-test 병행 — 정규성 가정 위배 가능 표본 크기에 대응.",
        ],
    }

    # 학습 단계별 인사이트
    result["learning_unit_insights"] = learning_unit_insights(result["longitudinal"]["achievement"])

    # 핵심 수치 5
    sat_total_mean = round_safe(
        sat_df[list(SAT_DOMAIN_AVG_COL.values())].mean(axis=1).mean()
    )
    ach_total_mean = round_safe(
        ach_df[list(ACH_DOMAIN_AVG_COL.values())].mean(axis=1).mean()
    )
    pooled_corr = result["correlations"]["pooled"]["satTotal_x_achTotal_r"] if result["correlations"].get("pooled") else None

    # 학습단계별 종단 변화 효과크기 최대
    max_dz_unit = None
    max_dz_val = None
    for u in result["learning_unit_insights"]:
        dz = u["raw"]["M1_to_M3_dz"]
        if dz is not None and (max_dz_val is None or abs(dz) > abs(max_dz_val)):
            max_dz_val = dz
            max_dz_unit = u["learning_unit"]

    # 집단 비교 최대 d
    max_d_group = None
    max_d_val = None
    for block_key in ["satisfaction_30s_vs_others", "achievement_30s_vs_others", "satisfaction_prior_experience", "achievement_prior_experience"]:
        for entry in result["group_comparisons"][block_key]["by_domain"]:
            d = entry.get("cohen_d")
            if d is not None and (max_d_val is None or abs(d) > abs(max_d_val)):
                max_d_val = d
                max_d_group = f"{block_key} / {entry['domain']}"

    result["key_figures"] = {
        "satisfaction_total_mean_5pt": sat_total_mean,
        "achievement_total_mean_5pt": ach_total_mean,
        "sat_x_ach_pooled_r": pooled_corr,
        "max_longitudinal_unit": max_dz_unit,
        "max_longitudinal_dz": round_safe(max_dz_val, 3),
        "max_group_diff_label": max_d_group,
        "max_group_diff_d": round_safe(max_d_val, 3),
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"[OK] Wrote {OUT_JSON}")
    print(f"[KEY] {json.dumps(result['key_figures'], ensure_ascii=False)}")


if __name__ == "__main__":
    main()
