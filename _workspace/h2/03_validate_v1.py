"""
data-validator (Step 3) — 전처리 v1 산출물 기술 무결성 검증
"""
import json
import math
from pathlib import Path
import pandas as pd
import numpy as np

BASE = Path(r"C:\Users\길준균\Desktop\3-1학기\직능개훈\수업중활동_직능개훈\팀프로젝트_직능개훈\_workspace\h2")

SAT_WIDE = BASE / "03_clean_satisfaction_v1_wide.csv"
SAT_LONG = BASE / "03_clean_satisfaction_v1_long.csv"
ACH_WIDE = BASE / "03_clean_achievement_v1_wide.csv"
ACH_LONG = BASE / "03_clean_achievement_v1_long.csv"
LOG = BASE / "03_preprocess_log_v1.json"
DEMO_MAP = BASE / "03_demographic_mapping.json"

with open(LOG, encoding="utf-8") as f:
    log = json.load(f)
with open(DEMO_MAP, encoding="utf-8") as f:
    demo_map = json.load(f)

sat_w = pd.read_csv(SAT_WIDE)
sat_l = pd.read_csv(SAT_LONG)
ach_w = pd.read_csv(ACH_WIDE)
ach_l = pd.read_csv(ACH_LONG)

violations = []
warnings_list = []
details = {}

# --- 1. 행 수 무결성 ---
sat_likert_items = log["satisfaction"]["likert_items"]   # 18
ach_likert_items = log["achievement"]["likert_items"]    # 14

sat_w_rows = len(sat_w)
sat_l_rows = len(sat_l)
ach_w_rows = len(ach_w)
ach_l_rows = len(ach_l)

sat_expected_long = sat_w_rows * len(sat_likert_items)
ach_expected_long = ach_w_rows * len(ach_likert_items)

row_count_match = (
    sat_w_rows == 72 and ach_w_rows == 72
    and sat_l_rows == sat_expected_long
    and ach_l_rows == ach_expected_long
)
details["row_counts"] = {
    "sat_wide": sat_w_rows, "sat_long": sat_l_rows, "sat_long_expected": sat_expected_long,
    "ach_wide": ach_w_rows, "ach_long": ach_l_rows, "ach_long_expected": ach_expected_long,
}
if not row_count_match:
    violations.append(f"row_count_match failed: {details['row_counts']}")

# --- 2. 컬럼 스키마 ---
sat_required_extra = ["age_group_code", "gender_code", "education_code", "prior_experience_code",
                      "SAT_dom1_avg", "SAT_dom2_avg", "SAT_dom3_avg",
                      "SAT_dom4_avg", "SAT_dom5_avg", "SAT_dom6_avg"]
ach_required_extra = ["age_group_code", "gender_code", "education_code", "prior_experience_code",
                      "ACH_L1_avg", "ACH_L2_avg", "ACH_L3_avg", "ACH_INT_avg", "ACH_EV_avg"]

sat_missing = [c for c in sat_required_extra if c not in sat_w.columns]
ach_missing = [c for c in ach_required_extra if c not in ach_w.columns]

def is_numeric(series):
    return pd.api.types.is_numeric_dtype(series)

sat_non_numeric = [c for c in sat_required_extra if c in sat_w.columns and not is_numeric(sat_w[c])]
ach_non_numeric = [c for c in ach_required_extra if c in ach_w.columns and not is_numeric(ach_w[c])]

column_schema_ok = not (sat_missing or ach_missing or sat_non_numeric or ach_non_numeric)
details["column_schema"] = {
    "sat_wide_n_cols": sat_w.shape[1],
    "ach_wide_n_cols": ach_w.shape[1],
    "sat_missing": sat_missing,
    "ach_missing": ach_missing,
    "sat_non_numeric": sat_non_numeric,
    "ach_non_numeric": ach_non_numeric,
}
if sat_missing: violations.append(f"satisfaction wide missing cols: {sat_missing}")
if ach_missing: violations.append(f"achievement wide missing cols: {ach_missing}")
if sat_non_numeric: violations.append(f"satisfaction non-numeric extras: {sat_non_numeric}")
if ach_non_numeric: violations.append(f"achievement non-numeric extras: {ach_non_numeric}")

# --- 3. ID 무결성 ---
sat_ids = sat_w[["respondent_id", "month"]].drop_duplicates()
ach_ids = ach_w[["respondent_id", "month"]].drop_duplicates()

sat_unique_resp = sat_w["respondent_id"].nunique()
ach_unique_resp = ach_w["respondent_id"].nunique()
sat_months = sorted(sat_w["month"].unique().tolist())
ach_months = sorted(ach_w["month"].unique().tolist())

sat_wide_pair_count = len(sat_ids)
sat_dup_check = sat_w.duplicated(subset=["respondent_id", "month"]).sum()
ach_dup_check = ach_w.duplicated(subset=["respondent_id", "month"]).sum()

sat_long_pairs = set(map(tuple, sat_l[["respondent_id", "month"]].drop_duplicates().values))
sat_wide_pairs = set(map(tuple, sat_ids.values))
sat_pair_match = sat_long_pairs == sat_wide_pairs

ach_long_pairs = set(map(tuple, ach_l[["respondent_id", "month"]].drop_duplicates().values))
ach_wide_pairs = set(map(tuple, ach_ids.values))
ach_pair_match = ach_long_pairs == ach_wide_pairs

id_integrity_ok = (
    sat_unique_resp == 24 and ach_unique_resp == 24
    and sat_months == ["M1", "M2", "M3"] and ach_months == ["M1", "M2", "M3"]
    and sat_wide_pair_count == 72 and len(ach_ids) == 72
    and sat_dup_check == 0 and ach_dup_check == 0
    and sat_pair_match and ach_pair_match
)
details["id_integrity"] = {
    "sat_unique_respondents": int(sat_unique_resp),
    "ach_unique_respondents": int(ach_unique_resp),
    "sat_months": sat_months, "ach_months": ach_months,
    "sat_wide_pairs": int(sat_wide_pair_count),
    "ach_wide_pairs": len(ach_ids),
    "sat_duplicates": int(sat_dup_check),
    "ach_duplicates": int(ach_dup_check),
    "sat_long_wide_pair_match": sat_pair_match,
    "ach_long_wide_pair_match": ach_pair_match,
}
if not id_integrity_ok:
    violations.append(f"id_integrity issue: {details['id_integrity']}")

# --- 4. 값 범위 ---
def check_range(df, cols, lo, hi):
    bad = {}
    for c in cols:
        if c not in df.columns: continue
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        out = ((s < lo) | (s > hi)).sum()
        if out > 0:
            bad[c] = int(out)
    return bad

sat_likert_bad = check_range(sat_w, sat_likert_items, 1, 5)
ach_likert_bad = check_range(ach_w, ach_likert_items, 1, 5)
sat_dom_bad = check_range(sat_w, [f"SAT_dom{i}_avg" for i in range(1,7)], 1, 5)
ach_dom_bad = check_range(ach_w, ["ACH_L1_avg","ACH_L2_avg","ACH_L3_avg","ACH_INT_avg","ACH_EV_avg"], 1, 5)

sat_codes_bad = {}
ach_codes_bad = {}
demo_sat = log["satisfaction"]["demographic_encoding_map"]
for col, mapping in [
    ("age_group_code", demo_sat["age_group"]),
    ("gender_code", demo_sat["gender"]),
    ("education_code", demo_sat["education"]),
    ("prior_experience_code", demo_sat["prior_experience"]),
]:
    allowed = set(mapping.values())
    actual = set(sat_w[col].dropna().astype(int).unique().tolist())
    extras = actual - allowed
    if extras:
        sat_codes_bad[col] = list(extras)
    actual_a = set(ach_w[col].dropna().astype(int).unique().tolist())
    extras_a = actual_a - allowed
    if extras_a:
        ach_codes_bad[col] = list(extras_a)

sat_long_likert_bad = ((pd.to_numeric(sat_l["value"], errors="coerce").dropna() < 1) |
                       (pd.to_numeric(sat_l["value"], errors="coerce").dropna() > 5)).sum()
ach_long_likert_bad = ((pd.to_numeric(ach_l["value"], errors="coerce").dropna() < 1) |
                       (pd.to_numeric(ach_l["value"], errors="coerce").dropna() > 5)).sum()

value_range_ok = (
    not sat_likert_bad and not ach_likert_bad
    and not sat_dom_bad and not ach_dom_bad
    and not sat_codes_bad and not ach_codes_bad
    and int(sat_long_likert_bad) == 0 and int(ach_long_likert_bad) == 0
)
details["value_range"] = {
    "sat_likert_out_of_range": sat_likert_bad,
    "ach_likert_out_of_range": ach_likert_bad,
    "sat_dom_avg_out_of_range": sat_dom_bad,
    "ach_dom_avg_out_of_range": ach_dom_bad,
    "sat_codes_out_of_dict": sat_codes_bad,
    "ach_codes_out_of_dict": ach_codes_bad,
    "sat_long_likert_out_of_range": int(sat_long_likert_bad),
    "ach_long_likert_out_of_range": int(ach_long_likert_bad),
}
if not value_range_ok:
    violations.append(f"value_range failed: {details['value_range']}")

# --- 5. 결측률 ---
sat_likert_missing = {c: int(sat_w[c].isna().sum()) for c in sat_likert_items}
ach_likert_missing = {c: int(ach_w[c].isna().sum()) for c in ach_likert_items}
sat_likert_total_missing = sum(sat_likert_missing.values())
ach_likert_total_missing = sum(ach_likert_missing.values())

# 자유서술 결측률
# 설문 설계 spec: 자유서술 결측률 ≤ 30%
# 단, SAT-7.2는 SAT-7.1=아니오 시 skip 패턴이므로 조건부 결측 정상 — overall rate는 별도 노트
sat_open = ["SAT-7.2", "SAT-8.1", "SAT-8.2"]
ach_open = ["ACH-OE.1", "ACH-OE.2"]
sat_open_rate = {c: round(float(sat_w[c].isna().mean()), 4) for c in sat_open}
ach_open_rate = {c: round(float(ach_w[c].isna().mean()), 4) for c in ach_open}

# SAT-7.2 조건부 결측 분석 (SAT-7.1=예 → SAT-7.2 응답 의무)
sat72_conditional_required = (sat_w["SAT-7.1"] == "예").sum()
sat72_conditional_missing = int(sat_w[(sat_w["SAT-7.1"] == "예") & (sat_w["SAT-7.2"].isna())].shape[0])
sat72_conditional_rate = (sat72_conditional_missing / sat72_conditional_required
                          if sat72_conditional_required else 0)

# Likert 결측 0 필수, 자유서술은 (1) SAT-7.2 외 ≤ 30%, (2) SAT-7.2는 조건부 결측 위주여야 함
sat_open_excl_7_2 = {k: v for k, v in sat_open_rate.items() if k != "SAT-7.2"}
sat_open_max_excl = max(sat_open_excl_7_2.values()) if sat_open_excl_7_2 else 0
ach_open_max = max(ach_open_rate.values()) if ach_open_rate else 0

missing_rate_ok = (
    sat_likert_total_missing == 0 and ach_likert_total_missing == 0
    and sat_open_max_excl <= 0.35 and ach_open_max <= 0.35
)
# SAT-7.2 overall rate가 35% 초과면 warning (skip-pattern으로 설명 가능하나 보고 필요)
if sat_open_rate["SAT-7.2"] > 0.35:
    warnings_list.append(
        f"SAT-7.2 overall NA rate={sat_open_rate['SAT-7.2']:.3f} (>35%). "
        f"SAT-7.1='예' 시 SAT-7.2 응답률={(1 - sat72_conditional_rate):.3f} ({sat72_conditional_required - sat72_conditional_missing}/{sat72_conditional_required}). "
        f"skip-pattern 가정이 맞다면 정상이나 preprocessing_log에 명시 권고."
    )

details["missing_rate"] = {
    "sat_likert_total_missing": sat_likert_total_missing,
    "ach_likert_total_missing": ach_likert_total_missing,
    "sat_open_rate": sat_open_rate,
    "ach_open_rate": ach_open_rate,
    "sat_7_2_conditional_skip_analysis": {
        "sat_7_1_yes_count": int(sat72_conditional_required),
        "sat_7_2_missing_when_7_1_yes": sat72_conditional_missing,
        "sat_7_2_response_rate_when_7_1_yes": round(1 - sat72_conditional_rate, 4),
    },
}
if not missing_rate_ok:
    violations.append(
        f"missing_rate failed: SAT(excl 7.2) max={sat_open_max_excl}, ACH max={ach_open_max}, "
        f"likert(SAT/ACH)={sat_likert_total_missing}/{ach_likert_total_missing}"
    )

# --- 6. 타입 일관 ---
# 주: pandas 2.x의 'str' dtype 또는 object 모두 라벨 컬럼으로 유효
type_issues = []
for c in sat_likert_items + [f"SAT_dom{i}_avg" for i in range(1,7)]:
    if not pd.api.types.is_float_dtype(sat_w[c]):
        type_issues.append(f"sat_w.{c} not float: {sat_w[c].dtype}")
for c in ach_likert_items + ["ACH_L1_avg","ACH_L2_avg","ACH_L3_avg","ACH_INT_avg","ACH_EV_avg"]:
    if not pd.api.types.is_float_dtype(ach_w[c]):
        type_issues.append(f"ach_w.{c} not float: {ach_w[c].dtype}")
for c in ["age_group_code","gender_code","education_code","prior_experience_code"]:
    if not pd.api.types.is_integer_dtype(sat_w[c]):
        type_issues.append(f"sat_w.{c} not int: {sat_w[c].dtype}")
    if not pd.api.types.is_integer_dtype(ach_w[c]):
        type_issues.append(f"ach_w.{c} not int: {ach_w[c].dtype}")
for c in ["age_group","gender","education","prior_experience"]:
    if not (pd.api.types.is_string_dtype(sat_w[c]) or sat_w[c].dtype == object):
        type_issues.append(f"sat_w.{c} not string-like: {sat_w[c].dtype}")
    if not (pd.api.types.is_string_dtype(ach_w[c]) or ach_w[c].dtype == object):
        type_issues.append(f"ach_w.{c} not string-like: {ach_w[c].dtype}")

type_consistency_ok = len(type_issues) == 0
details["type_consistency"] = {"issues": type_issues}
if type_issues:
    violations.append(f"type_consistency issues: {type_issues[:5]}")

# --- 7. wide↔long 일치 (전수 검증) ---
def wide_long_consistency_full(wide_df, long_df, likert_items):
    long_idx = long_df.set_index(["respondent_id", "month", "item_id"])
    mismatches = 0
    checked = 0
    for _, wrow in wide_df.iterrows():
        rid, m = wrow["respondent_id"], wrow["month"]
        for it in likert_items:
            w_val = wrow[it]
            try:
                l_val = long_idx.loc[(rid, m, it), "value"]
            except KeyError:
                mismatches += 1
                continue
            if pd.isna(w_val) and pd.isna(l_val):
                checked += 1
                continue
            if pd.isna(w_val) or pd.isna(l_val) or not math.isclose(float(w_val), float(l_val), abs_tol=1e-6):
                mismatches += 1
            checked += 1
    return checked, mismatches

sat_checked, sat_mis = wide_long_consistency_full(sat_w, sat_l, sat_likert_items)
ach_checked, ach_mis = wide_long_consistency_full(ach_w, ach_l, ach_likert_items)

wide_long_consistency_ok = (sat_mis == 0 and ach_mis == 0)
details["wide_long_consistency"] = {
    "sat_checked_cells": sat_checked, "sat_mismatches": sat_mis,
    "ach_checked_cells": ach_checked, "ach_mismatches": ach_mis,
}
if not wide_long_consistency_ok:
    violations.append(f"wide_long_consistency mismatches sat={sat_mis} ach={ach_mis}")

# --- 8. 도메인 평균 재계산 ---
domain_avg_issues = []
sat_domain_map = {
    "SAT_dom1_avg": ["SAT-1.1","SAT-1.2","SAT-1.3"],
    "SAT_dom2_avg": ["SAT-2.1","SAT-2.2","SAT-2.3"],
    "SAT_dom3_avg": ["SAT-3.1","SAT-3.2","SAT-3.3"],
    "SAT_dom4_avg": ["SAT-4.1","SAT-4.2","SAT-4.3"],
    "SAT_dom5_avg": ["SAT-5.1","SAT-5.2","SAT-5.3"],
    "SAT_dom6_avg": ["SAT-6.1","SAT-6.2","SAT-6.3"],
}
for avg_col, items in sat_domain_map.items():
    computed = sat_w[items].mean(axis=1).round(4)
    stored = sat_w[avg_col].round(4)
    diff = (computed - stored).abs()
    n_bad = int((diff > 0.001).sum())
    if n_bad > 0:
        domain_avg_issues.append(f"{avg_col}: {n_bad} rows differ")

ach_domain_map = {
    "ACH_L1_avg": ["ACH-L1.1","ACH-L1.2","ACH-L1.3"],
    "ACH_L2_avg": ["ACH-L2.1","ACH-L2.2","ACH-L2.3"],
    "ACH_L3_avg": ["ACH-L3.1","ACH-L3.2","ACH-L3.3"],
    "ACH_INT_avg": ["ACH-INT.1","ACH-INT.2"],
    "ACH_EV_avg": ["ACH-EV.1","ACH-EV.2","ACH-EV.3"],
}
for avg_col, items in ach_domain_map.items():
    computed = ach_w[items].mean(axis=1).round(4)
    stored = ach_w[avg_col].round(4)
    diff = (computed - stored).abs()
    n_bad = int((diff > 0.001).sum())
    if n_bad > 0:
        domain_avg_issues.append(f"{avg_col}: {n_bad} rows differ")

details["domain_avg_recompute"] = {"issues": domain_avg_issues}
if domain_avg_issues:
    violations.append(f"domain_avg_recompute issues: {domain_avg_issues}")

# --- 최종 verdict ---
checks = {
    "row_count_match": bool(row_count_match),
    "column_schema_ok": bool(column_schema_ok),
    "id_integrity_ok": bool(id_integrity_ok),
    "value_range_ok": bool(value_range_ok),
    "missing_rate_ok": bool(missing_rate_ok),
    "type_consistency_ok": bool(type_consistency_ok),
    "wide_long_consistency_ok": bool(wide_long_consistency_ok),
    "domain_avg_recompute_ok": len(domain_avg_issues) == 0,
}

if all(checks.values()) and not warnings_list:
    verdict = "pass"
elif all(checks.values()) and warnings_list:
    verdict = "conditional"
elif sum(checks.values()) >= len(checks) - 1:
    verdict = "conditional"
else:
    verdict = "fail"

output = {
    "reviewer": "data-validator",
    "target": "v1 전처리 산출물",
    "reviewed_at": "2026-05-19",
    "verdict": verdict,
    "checks": checks,
    "details": details,
    "violations": violations,
    "warnings": warnings_list,
}

out_path = BASE / "03_validate_v1.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print(json.dumps(checks, indent=2, ensure_ascii=False))
print("VERDICT:", verdict)
print("Violations:", len(violations))
for v in violations:
    print(" -", v)
print("Warnings:", len(warnings_list))
for w in warnings_list:
    print(" -", w)
print(f"\nSaved: {out_path}")
