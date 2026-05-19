# -*- coding: utf-8 -*-
"""
H2 Step 3 — preprocessing-analyst (v1)
입력: _workspace/h2/02_dummy_{satisfaction,achievement}_v3.csv
출력:
  - 03_clean_satisfaction_v1_wide.csv / _long.csv
  - 03_clean_achievement_v1_wide.csv / _long.csv
  - 03_preprocess_log_v1.json
  - output/h2/preprocess_report_v1.md (별도 작성 — 본 스크립트는 데이터/로그까지 산출)
처리 항목:
  1. 결측치 (Likert 평균대체 + 2개 초과 시 listwise; 자유서술 NA 표준화; SAT-7.1 NA 유지)
  2. 이상치 (Likert [1,5] 범위 / 직선응답 / 응답자 평균 IQR 1.5)
  3. 역코딩 (설계서 reverse_coded:true 항목 — v1 설계에는 없음 → 0건)
  4. 도메인/단계 평균 컬럼 추가
  5. 인구통계 인코딩 매핑 사전 (라벨 유지 + ordinal 코드 컬럼 추가)
  6. long-format 변환
"""

from __future__ import annotations

import json
from collections import OrderedDict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(r"C:\Users\길준균\Desktop\3-1학기\직능개훈\수업중활동_직능개훈\팀프로젝트_직능개훈")
WS = ROOT / "_workspace" / "h2"
OUT = ROOT / "output" / "h2"

SAT_IN = WS / "02_dummy_satisfaction_v3.csv"
ACH_IN = WS / "02_dummy_achievement_v3.csv"
SAT_SURVEY = WS / "01_survey_satisfaction_v1.json"
ACH_SURVEY = WS / "01_survey_achievement_v1.json"
META = WS / "02_meta_v3.json"
DM_MAP = WS / "03_demographic_mapping.json"

SAT_WIDE_OUT = WS / "03_clean_satisfaction_v1_wide.csv"
SAT_LONG_OUT = WS / "03_clean_satisfaction_v1_long.csv"
ACH_WIDE_OUT = WS / "03_clean_achievement_v1_wide.csv"
ACH_LONG_OUT = WS / "03_clean_achievement_v1_long.csv"
LOG_OUT = WS / "03_preprocess_log_v1.json"

DEMO_COLS = ["age_group", "gender", "education", "prior_experience"]

# v3 실제 라벨 (설문 설계서·매핑표 확인)
AGE_ORDER = ["20대 미만", "20대", "30대", "40대", "50대 이상"]
EDU_ORDER = ["고졸 이하", "전문대졸", "대졸", "대학원 이상"]
EXP_ORDER = ["없음", "6개월 미만", "6개월~2년", "2년 이상"]
GENDER_MAP = {"남성": 0, "여성": 1, "응답하지 않음": -1}  # 명목변수, -1=비응답

# 메타에서 항목 카테고리 정의 가져오기
meta = json.loads(META.read_text(encoding="utf-8"))
SAT_LIKERT = meta["satisfaction"]["likert_items"]
SAT_CAT = meta["satisfaction"]["categories"]  # {"1":[...], "2":[...], ...}
ACH_LIKERT = meta["achievement"]["likert_items"]
ACH_CAT = meta["achievement"]["categories"]   # {"L1":[...], "L2":[...], ...}

# 자유서술/비-Likert
SAT_OPEN = ["SAT-7.2", "SAT-8.1", "SAT-8.2"]
SAT_BINARY = ["SAT-7.1"]
SAT_MULTI = ["SAT-10.1"]
ACH_OPEN = ["ACH-OE.1", "ACH-OE.2"]

# 역코딩 항목 식별 (만족도·성취도 설계서)
def find_reverse_coded_items(survey_path: Path) -> list[str]:
    spec = json.loads(survey_path.read_text(encoding="utf-8"))
    rev: list[str] = []
    for ind in spec.get("indicators", []):
        for it in ind.get("items", []):
            if it.get("reverse_coded") is True:
                rev.append(it["item_id"])
    return rev

SAT_REVERSE = find_reverse_coded_items(SAT_SURVEY)
ACH_REVERSE = find_reverse_coded_items(ACH_SURVEY)


def read_csv_utf8sig(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="utf-8-sig")


def standardize_open_text(df: pd.DataFrame, cols: list[str]) -> tuple[pd.DataFrame, dict[str, int]]:
    counts: dict[str, int] = {}
    for c in cols:
        if c not in df.columns:
            continue
        s = df[c].astype("string")
        # 공백·NaN·빈 문자열 → NA 표준화
        s = s.replace({"": pd.NA, "nan": pd.NA, "NaN": pd.NA, "None": pd.NA})
        s = s.where(s.notna() & (s.str.strip().str.len() > 0), other=pd.NA)
        df[c] = s
        counts[c] = int(s.isna().sum())
    return df, counts


def coerce_likert(df: pd.DataFrame, cols: list[str]) -> tuple[pd.DataFrame, list[dict]]:
    """Likert 컬럼을 float로 강제하고 [1,5] 범위 밖이면 NaN + 플래그."""
    flags: list[dict] = []
    for c in cols:
        if c not in df.columns:
            continue
        df[c] = pd.to_numeric(df[c], errors="coerce")
        # 범위 밖
        bad = df[(df[c] < 1) | (df[c] > 5)]
        for _, r in bad.iterrows():
            flags.append({
                "respondent_id": r["respondent_id"],
                "month": r["month"],
                "item_id": c,
                "value": float(r[c]),
                "reason": "out_of_range_[1,5]",
            })
        df.loc[(df[c] < 1) | (df[c] > 5), c] = np.nan
    return df, flags


def reverse_code(df: pd.DataFrame, items: list[str]) -> list[dict]:
    samples: list[dict] = []
    for it in items:
        if it not in df.columns:
            continue
        before = df[it].copy()
        df[it] = 6 - df[it]
        # 첫 응답자 첫 시점 sample
        if not before.empty:
            first_idx = before.first_valid_index()
            if first_idx is not None:
                samples.append({
                    "item_id": it,
                    "respondent_id": df.loc[first_idx, "respondent_id"],
                    "month": df.loc[first_idx, "month"],
                    "before": float(before.loc[first_idx]),
                    "after": float(df.loc[first_idx, it]),
                })
    return samples


def impute_missing_likert(
    df: pd.DataFrame, cat_map: dict[str, list[str]], threshold: int = 2
) -> tuple[pd.DataFrame, dict, list[dict]]:
    """카테고리별 동일 시점·동일 카테고리 평균으로 단일 결측 대체.
    한 응답자(한 시점)에서 결측 > threshold 면 해당 행 제외.
    """
    imputed_count: dict[str, int] = {}
    dropped_rows: list[dict] = []

    # 행 단위 총 결측 수 (Likert만)
    likert_cols = [c for cats in cat_map.values() for c in cats]
    row_na = df[likert_cols].isna().sum(axis=1)
    drop_mask = row_na > threshold
    for idx in df.index[drop_mask]:
        dropped_rows.append({
            "respondent_id": df.at[idx, "respondent_id"],
            "month": df.at[idx, "month"],
            "missing_count": int(row_na.loc[idx]),
            "reason": f"likert missing > {threshold}",
        })
    df = df.loc[~drop_mask].copy()

    # 단일 결측: 동일 시점 × 동일 카테고리 평균으로 대체
    for cat, items in cat_map.items():
        for it in items:
            if it not in df.columns:
                continue
            na_mask = df[it].isna()
            if not na_mask.any():
                continue
            for idx in df.index[na_mask]:
                month = df.at[idx, "month"]
                # 동일 시점·동일 카테고리(현재 item 제외) 평균
                peers = [x for x in items if x != it]
                same_month = df[df["month"] == month]
                mean_val = same_month[peers].stack().mean()
                df.at[idx, it] = mean_val
                imputed_count[it] = imputed_count.get(it, 0) + 1
    return df, imputed_count, dropped_rows


def add_domain_means(df: pd.DataFrame, cat_map: dict[str, list[str]], prefix: str) -> tuple[pd.DataFrame, list[str]]:
    added: list[str] = []
    for cat, items in cat_map.items():
        col_name = f"{prefix}_{cat}_avg"
        valid_items = [c for c in items if c in df.columns]
        if not valid_items:
            continue
        df[col_name] = df[valid_items].mean(axis=1).round(4)
        added.append(col_name)
    return df, added


def detect_straight_lining(df: pd.DataFrame, likert_cols: list[str]) -> list[dict]:
    flags: list[dict] = []
    for idx, row in df.iterrows():
        vals = row[likert_cols].dropna().unique()
        if len(vals) == 1 and not pd.isna(vals[0]):
            flags.append({
                "respondent_id": row["respondent_id"],
                "month": row["month"],
                "constant_value": float(vals[0]),
                "reason": "straight_lining",
            })
    return flags


def detect_iqr_outliers(df: pd.DataFrame, likert_cols: list[str]) -> list[dict]:
    means = df[likert_cols].mean(axis=1)
    q1, q3 = means.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    flags: list[dict] = []
    for idx, m in means.items():
        if m < lower or m > upper:
            flags.append({
                "respondent_id": df.at[idx, "respondent_id"],
                "month": df.at[idx, "month"],
                "row_mean": round(float(m), 4),
                "reason": f"row_mean outside [{round(lower,2)}, {round(upper,2)}]",
            })
    return flags


def encode_demographics(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    mapping = {
        "age_group": {v: i for i, v in enumerate(AGE_ORDER)},
        "education": {v: i for i, v in enumerate(EDU_ORDER)},
        "prior_experience": {v: i for i, v in enumerate(EXP_ORDER)},
        "gender": GENDER_MAP,
    }
    df["age_group_code"] = df["age_group"].map(mapping["age_group"])
    df["education_code"] = df["education"].map(mapping["education"])
    df["prior_experience_code"] = df["prior_experience"].map(mapping["prior_experience"])
    df["gender_code"] = df["gender"].map(mapping["gender"])
    return df, mapping


def to_long_likert(
    df: pd.DataFrame, likert_cols: list[str], item_to_domain: dict[str, str], reverse_set: set[str], demo_cols: list[str]
) -> pd.DataFrame:
    id_vars = ["respondent_id", "month"] + demo_cols
    long_df = df[id_vars + likert_cols].melt(
        id_vars=id_vars, value_vars=likert_cols, var_name="item_id", value_name="value"
    )
    long_df["domain"] = long_df["item_id"].map(item_to_domain)
    long_df["reverse_coded"] = long_df["item_id"].isin(reverse_set)
    return long_df


def build_item_to_domain(cat_map: dict[str, list[str]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for cat, items in cat_map.items():
        for it in items:
            out[it] = cat
    return out


# ============================ Pipeline ============================
log: dict = OrderedDict()
log["produced_at"] = "2026-05-19"
log["produced_by"] = "preprocessing-analyst (Step 3 Producer v1)"
log["inputs"] = {
    "satisfaction_csv": str(SAT_IN),
    "achievement_csv": str(ACH_IN),
    "meta": str(META),
    "satisfaction_survey": str(SAT_SURVEY),
    "achievement_survey": str(ACH_SURVEY),
    "demographic_mapping": str(DM_MAP),
}
log["policies"] = {
    "missing_likert_impute": "동일 시점·동일 카테고리 동료 항목 평균 대체",
    "missing_likert_listwise_threshold": "한 행(응답자 1시점)에서 Likert 결측 > 2 → 행 제외",
    "missing_open_ended": "빈 문자열/None/공백 → pd.NA 표준화 (자유서술 30% 의도 결측 보존)",
    "binary_missing": "SAT-7.1(추천여부) 결측은 NA 유지, 대체 없음",
    "outlier_likert_range": "[1,5] 밖 → NaN 처리 + 플래그",
    "outlier_straight_lining": "한 행 Likert 전체 동일값 → 플래그(제외 안함)",
    "outlier_iqr": "응답자 행 평균 IQR 1.5배 밖 → 플래그(제외 안함)",
    "reverse_coding": "설문 설계서 reverse_coded:true 항목에 (6 - x) 적용",
    "demographic_encoding": "라벨 유지 + ordinal/nominal 코드 컬럼 추가",
    "domain_means": "Likert 도메인별 평균을 wide CSV 컬럼으로 추가",
    "long_format": "respondent_id × month × item_id long 변환 + domain 컬럼 + reverse_coded 플래그",
}

# -------- 1. 만족도 처리 --------
sat = read_csv_utf8sig(SAT_IN)
sat_rows_input = len(sat)
sat_likert = SAT_LIKERT.copy()
sat_cat_map = {f"dom{k}": v for k, v in SAT_CAT.items()}  # 컬럼 prefix: SAT_dom1_avg ...
sat_item_to_domain = build_item_to_domain(sat_cat_map)

# 1a. Likert 강제 형변환 + 범위 outlier
sat, sat_range_flags = coerce_likert(sat, sat_likert)
# 1b. 자유서술 NA 표준화
sat, sat_open_na = standardize_open_text(sat, SAT_OPEN)
# 1c. SAT-7.1 binary NA 유지 (변환 없음). 단, 공백 표준화
sat[SAT_BINARY[0]] = sat[SAT_BINARY[0]].astype("string").replace({"": pd.NA, "nan": pd.NA})
sat7_na = int(sat[SAT_BINARY[0]].isna().sum())
# 1d. 역코딩 (현 설계서 reverse_coded 없음 → 0건)
sat_reverse_samples = reverse_code(sat, SAT_REVERSE)
# 1e. 결측 대체 + 행 제외
sat, sat_imputed, sat_dropped = impute_missing_likert(sat, sat_cat_map, threshold=2)
# 1f. 이상치 플래그 (직선응답, IQR)
sat_straight = detect_straight_lining(sat, sat_likert)
sat_iqr_flags = detect_iqr_outliers(sat, sat_likert)
# 1g. 도메인 평균 추가
sat, sat_added_cols = add_domain_means(sat, sat_cat_map, prefix="SAT")
# 1h. 인구통계 인코딩
sat, sat_demo_map = encode_demographics(sat)

# 컬럼 순서: meta + demo + demo_code + likert + non_likert + domain_avg
sat_final_cols = (
    ["respondent_id", "month"] + DEMO_COLS
    + ["age_group_code", "gender_code", "education_code", "prior_experience_code"]
    + sat_likert + SAT_BINARY + SAT_OPEN + SAT_MULTI
    + sat_added_cols
)
sat_final_cols = [c for c in sat_final_cols if c in sat.columns]
sat_wide = sat[sat_final_cols].copy()
sat_wide.to_csv(SAT_WIDE_OUT, index=False, encoding="utf-8-sig")

# long format (Likert만 — 자유서술/binary는 별도 분리 가능)
sat_long = to_long_likert(
    sat_wide, sat_likert, sat_item_to_domain, set(SAT_REVERSE), DEMO_COLS
)
sat_long.to_csv(SAT_LONG_OUT, index=False, encoding="utf-8-sig")

# -------- 2. 성취도 처리 --------
ach = read_csv_utf8sig(ACH_IN)
ach_rows_input = len(ach)
ach_likert = ACH_LIKERT.copy()
ach_cat_map = ACH_CAT.copy()  # {"L1":[...], ..., "INT":[...], "EV":[...]}
ach_item_to_domain = build_item_to_domain(ach_cat_map)

ach, ach_range_flags = coerce_likert(ach, ach_likert)
ach, ach_open_na = standardize_open_text(ach, ACH_OPEN)
ach_reverse_samples = reverse_code(ach, ACH_REVERSE)
ach, ach_imputed, ach_dropped = impute_missing_likert(ach, ach_cat_map, threshold=2)
ach_straight = detect_straight_lining(ach, ach_likert)
ach_iqr_flags = detect_iqr_outliers(ach, ach_likert)
ach, ach_added_cols = add_domain_means(ach, ach_cat_map, prefix="ACH")
ach, ach_demo_map = encode_demographics(ach)

ach_final_cols = (
    ["respondent_id", "month"] + DEMO_COLS
    + ["age_group_code", "gender_code", "education_code", "prior_experience_code"]
    + ach_likert + ACH_OPEN
    + ach_added_cols
)
ach_final_cols = [c for c in ach_final_cols if c in ach.columns]
ach_wide = ach[ach_final_cols].copy()
ach_wide.to_csv(ACH_WIDE_OUT, index=False, encoding="utf-8-sig")

ach_long = to_long_likert(
    ach_wide, ach_likert, ach_item_to_domain, set(ACH_REVERSE), DEMO_COLS
)
ach_long.to_csv(ACH_LONG_OUT, index=False, encoding="utf-8-sig")

# -------- 3. 로그 저장 --------
log["satisfaction"] = {
    "rows_input": sat_rows_input,
    "rows_dropped": len(sat_dropped),
    "rows_output": len(sat_wide),
    "loss_rate_pct": round(100 * len(sat_dropped) / max(sat_rows_input, 1), 4),
    "likert_items": sat_likert,
    "likert_imputed": sat_imputed,
    "likert_range_outliers": sat_range_flags,
    "straight_lining_flags": sat_straight,
    "iqr_outlier_flags": sat_iqr_flags,
    "open_ended_na_counts": sat_open_na,
    "binary_na_count_SAT-7.1": sat7_na,
    "reverse_coded_items": SAT_REVERSE,
    "reverse_coding_samples": sat_reverse_samples,
    "domain_avg_cols_added": sat_added_cols,
    "demographic_encoding_map": sat_demo_map,
    "wide_csv": str(SAT_WIDE_OUT),
    "long_csv": str(SAT_LONG_OUT),
    "wide_csv_columns_n": len(sat_wide.columns),
    "long_rows": len(sat_long),
}
log["achievement"] = {
    "rows_input": ach_rows_input,
    "rows_dropped": len(ach_dropped),
    "rows_output": len(ach_wide),
    "loss_rate_pct": round(100 * len(ach_dropped) / max(ach_rows_input, 1), 4),
    "likert_items": ach_likert,
    "likert_imputed": ach_imputed,
    "likert_range_outliers": ach_range_flags,
    "straight_lining_flags": ach_straight,
    "iqr_outlier_flags": ach_iqr_flags,
    "open_ended_na_counts": ach_open_na,
    "reverse_coded_items": ACH_REVERSE,
    "reverse_coding_samples": ach_reverse_samples,
    "domain_avg_cols_added": ach_added_cols,
    "demographic_encoding_map": ach_demo_map,
    "wide_csv": str(ACH_WIDE_OUT),
    "long_csv": str(ACH_LONG_OUT),
    "wide_csv_columns_n": len(ach_wide.columns),
    "long_rows": len(ach_long),
}
log["self_check"] = {
    "loss_rate_<=_10pct": (
        log["satisfaction"]["loss_rate_pct"] <= 10
        and log["achievement"]["loss_rate_pct"] <= 10
    ),
    "all_likert_in_[1,5]": (
        len(sat_range_flags) == 0 and len(ach_range_flags) == 0
        and bool(((sat_wide[sat_likert] >= 1) & (sat_wide[sat_likert] <= 5)).all().all())
        and bool(((ach_wide[ach_likert] >= 1) & (ach_wide[ach_likert] <= 5)).all().all())
    ),
    "reverse_coding_consistent": (
        len(sat_reverse_samples) == len(SAT_REVERSE)
        and len(ach_reverse_samples) == len(ACH_REVERSE)
    ),
    "encoding_consistent": bool(
        sat_wide[["age_group_code", "education_code", "prior_experience_code"]].notna().all().all()
        and ach_wide[["age_group_code", "education_code", "prior_experience_code"]].notna().all().all()
    ),
}

LOG_OUT.write_text(json.dumps(log, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
print(f"[OK] satisfaction wide → {SAT_WIDE_OUT.name} ({len(sat_wide)} rows × {len(sat_wide.columns)} cols)")
print(f"[OK] satisfaction long → {SAT_LONG_OUT.name} ({len(sat_long)} rows)")
print(f"[OK] achievement  wide → {ACH_WIDE_OUT.name} ({len(ach_wide)} rows × {len(ach_wide.columns)} cols)")
print(f"[OK] achievement  long → {ACH_LONG_OUT.name} ({len(ach_long)} rows)")
print(f"[OK] log → {LOG_OUT.name}")
print(f"[SELF-CHECK] {log['self_check']}")
