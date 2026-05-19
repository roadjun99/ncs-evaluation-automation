# -*- coding: utf-8 -*-
"""
H2 Step 2 - Dummy data generator v3 (longitudinal M1+M2+M3, no Likert missing,
distribution spread, demographic mapping preserved).

Policy (v2 -> v3 changes):
  - N=24 respondents x 3 timepoints (M1/M2/M3) = 72 rows, within-subject (same ID)
  - Likert missing rate: 5% (v1/v2) -> 0% (v3); open-ended keeps ~30% missing
  - Learning-effect slope:
      satisfaction baseline: M1=3.8 -> M2=4.0 -> M3=4.1
      achievement  baseline: M1=2.7 -> M2=3.3 -> M3=3.9
  - Distribution spread:
      category_latent_sd: 0.4 -> 0.5
      item_noise_sd     : 0.6 -> 0.7
      respondent_latent_sd: 1.0 (unchanged)
  - Satisfaction 5-point straight-line block: per-respondent random 1~2 categories
    get -0.8 latent boost (intentional weak-spot category)
  - Achievement 3-point center block: M1->M3 slope spreads scores 2..5 naturally
  - Demographic mapping: SAT-9.x / ACH-DM.x preserved in meta JSON
"""

import csv
import json
import math
import random
from pathlib import Path

SEED = 2026
N = 24
MONTHS = ["M1", "M2", "M3"]

ROOT = Path(__file__).resolve().parent
OUT_SAT = ROOT / "02_dummy_satisfaction_v3.csv"
OUT_ACH = ROOT / "02_dummy_achievement_v3.csv"
OUT_META = ROOT / "02_meta_v3.json"

# ---- Survey item structure (mirrors 01_survey_*_v1(.1).json) -----------------

SAT_CATEGORIES = {
    "1": ["SAT-1.1", "SAT-1.2", "SAT-1.3"],
    "2": ["SAT-2.1", "SAT-2.2", "SAT-2.3"],
    "3": ["SAT-3.1", "SAT-3.2", "SAT-3.3"],
    "4": ["SAT-4.1", "SAT-4.2", "SAT-4.3"],
    "5": ["SAT-5.1", "SAT-5.2", "SAT-5.3"],
    "6": ["SAT-6.1", "SAT-6.2", "SAT-6.3"],
}
SAT_LIKERT = [it for items in SAT_CATEGORIES.values() for it in items]

ACH_CATEGORIES = {
    "L1": ["ACH-L1.1", "ACH-L1.2", "ACH-L1.3"],
    "L2": ["ACH-L2.1", "ACH-L2.2", "ACH-L2.3"],
    "L3": ["ACH-L3.1", "ACH-L3.2", "ACH-L3.3"],
    "INT": ["ACH-INT.1", "ACH-INT.2"],
    "EV":  ["ACH-EV.1", "ACH-EV.2", "ACH-EV.3"],
}
ACH_LIKERT = [it for items in ACH_CATEGORIES.values() for it in items]

# Baselines for each timepoint
SAT_BASELINE = {"M1": 3.8, "M2": 4.0, "M3": 4.1}
ACH_BASELINE = {"M1": 2.7, "M2": 3.3, "M3": 3.9}

# Latent SDs
RESPONDENT_LATENT_SD = 1.0
CATEGORY_LATENT_SD = 0.5
ITEM_NOISE_SD = 0.65
LATENT_CORRELATION = 0.78  # satisfaction <-> achievement (same respondent)
# Note: bumped 0.55 -> 0.78 to overcome the cross-month baseline shift effect
# (achievement baseline moves +1.2 across M1->M3 vs satisfaction +0.3, which
# otherwise dilutes the per-respondent correlation signal in the pooled sample).

# Weak-spot category boost (anti straight-line for satisfaction)
SAT_WEAK_BOOST = -0.8
SAT_WEAK_CAT_PER_RESPONDENT = (1, 2)  # 1~2 categories per respondent get the boost

# Demographic options
AGE = ["20대 미만", "20대", "30대", "40대", "50대 이상"]
GENDER = ["남성", "여성", "응답하지 않음"]
EDU = ["고졸 이하", "전문대졸", "대졸", "대학원 이상"]
PRIOR = ["없음", "6개월 미만", "6개월~2년", "2년 이상"]
AGE_P = [0.05, 0.45, 0.30, 0.15, 0.05]
GENDER_P = [0.55, 0.40, 0.05]
EDU_P = [0.05, 0.20, 0.55, 0.20]
PRIOR_P = [0.30, 0.30, 0.25, 0.15]


# ---- Helpers -----------------------------------------------------------------

def weighted_choice(rng: random.Random, options, weights):
    return rng.choices(options, weights=weights, k=1)[0]


def bivariate_normal(rng: random.Random, mu_x: float, mu_y: float, sd: float, rho: float):
    """Generate correlated pair (x, y) ~ N(mu, sd) with correlation rho."""
    z1 = rng.gauss(0, 1)
    z2 = rng.gauss(0, 1)
    x = mu_x + sd * z1
    y = mu_y + sd * (rho * z1 + math.sqrt(1 - rho ** 2) * z2)
    return x, y


def to_likert(score: float, rng: random.Random) -> int:
    """Clip to [1, 5] and round to nearest integer."""
    return max(1, min(5, int(round(score))))


def gen_open_text(rng: random.Random, missing_rate: float = 0.30):
    if rng.random() < missing_rate:
        return ""
    return "(자유서술 — 더미)"


# ---- Build respondent profiles (constant across M1/M2/M3) -------------------

def build_respondents(rng: random.Random):
    respondents = []
    for i in range(1, N + 1):
        rid = f"R{i:03d}"
        # Respondent-level latent ability/satisfaction (correlated)
        lat_sat, lat_ach = bivariate_normal(
            rng, mu_x=0.0, mu_y=0.0, sd=RESPONDENT_LATENT_SD, rho=LATENT_CORRELATION
        )
        # Demographics (constant across months)
        demo = {
            "age_group": weighted_choice(rng, AGE, AGE_P),
            "gender": weighted_choice(rng, GENDER, GENDER_P),
            "education": weighted_choice(rng, EDU, EDU_P),
            "prior_experience": weighted_choice(rng, PRIOR, PRIOR_P),
        }
        # Category-level deviations (respondent-specific per category)
        sat_cat_latent = {c: rng.gauss(0, CATEGORY_LATENT_SD) for c in SAT_CATEGORIES}
        ach_cat_latent = {c: rng.gauss(0, CATEGORY_LATENT_SD) for c in ACH_CATEGORIES}
        # Weak-spot satisfaction categories: pick 1~2 distinct categories
        n_weak = rng.randint(*SAT_WEAK_CAT_PER_RESPONDENT)
        weak_cats = rng.sample(list(SAT_CATEGORIES.keys()), n_weak)
        for wc in weak_cats:
            sat_cat_latent[wc] += SAT_WEAK_BOOST
        respondents.append({
            "id": rid,
            "lat_sat": lat_sat,
            "lat_ach": lat_ach,
            "demo": demo,
            "sat_cat_latent": sat_cat_latent,
            "ach_cat_latent": ach_cat_latent,
            "weak_cats": weak_cats,
        })
    return respondents


# ---- Generate Likert response for one item ----------------------------------

def likert_score(baseline: float, latent_overall: float, cat_latent: float, rng: random.Random) -> int:
    raw = baseline + latent_overall + cat_latent + rng.gauss(0, ITEM_NOISE_SD)
    return to_likert(raw, rng)


# ---- Satisfaction CSV --------------------------------------------------------

SAT_EXTRA = ["SAT-7.1", "SAT-7.2", "SAT-8.1", "SAT-8.2", "SAT-10.1"]
SAT_COLUMNS = (
    ["respondent_id", "month", "age_group", "gender", "education", "prior_experience"]
    + SAT_LIKERT + SAT_EXTRA
)
IMPROVEMENT_AREAS = [
    "수업 진행 방식", "수업 난이도", "학습자 소통",
    "피드백 품질", "평가 방식", "학습 자료/콘텐츠",
]


def gen_satisfaction_row(resp, month, rng):
    base = SAT_BASELINE[month]
    row = {
        "respondent_id": resp["id"],
        "month": month,
        "age_group": resp["demo"]["age_group"],
        "gender": resp["demo"]["gender"],
        "education": resp["demo"]["education"],
        "prior_experience": resp["demo"]["prior_experience"],
    }
    likert_values = []
    for cat, items in SAT_CATEGORIES.items():
        cat_lat = resp["sat_cat_latent"][cat]
        for it in items:
            v = likert_score(base, resp["lat_sat"], cat_lat, rng)
            row[it] = float(v)
            likert_values.append(v)
    # SAT-7.1 binary recommend (probability scales with overall satisfaction)
    avg_sat = sum(likert_values) / len(likert_values)
    p_yes = max(0.05, min(0.95, 0.20 + 0.18 * (avg_sat - 3.0)))
    rec = "예" if rng.random() < p_yes else "아니오"
    row["SAT-7.1"] = rec
    # SAT-7.2 short text reason (~50% missing)
    if rng.random() < 0.50:
        row["SAT-7.2"] = ""
    else:
        row["SAT-7.2"] = "구체적 피드백" if rec == "예" else "난이도 편차"
    # SAT-8.1, SAT-8.2 open ended (30% missing)
    row["SAT-8.1"] = gen_open_text(rng, 0.30)
    row["SAT-8.2"] = gen_open_text(rng, 0.30)
    # SAT-10.1 pick 3 areas (slightly weighted by weak categories of respondent)
    weak_map = {"2": "수업 진행 방식", "3": "수업 난이도", "4": "학습자 소통",
                "5": "피드백 품질", "6": "평가 방식"}
    biased = [weak_map[c] for c in resp["weak_cats"] if c in weak_map]
    pool = list(set(IMPROVEMENT_AREAS) - set(biased))
    rng.shuffle(pool)
    picks = biased + pool
    picks = picks[:3]
    row["SAT-10.1"] = ";".join(picks)
    return row


# ---- Achievement CSV --------------------------------------------------------

ACH_EXTRA = ["ACH-OE.1", "ACH-OE.2"]
ACH_COLUMNS = (
    ["respondent_id", "month", "age_group", "gender", "education", "prior_experience"]
    + ACH_LIKERT + ACH_EXTRA
)


def gen_achievement_row(resp, month, rng):
    base = ACH_BASELINE[month]
    row = {
        "respondent_id": resp["id"],
        "month": month,
        "age_group": resp["demo"]["age_group"],
        "gender": resp["demo"]["gender"],
        "education": resp["demo"]["education"],
        "prior_experience": resp["demo"]["prior_experience"],
    }
    for cat, items in ACH_CATEGORIES.items():
        cat_lat = resp["ach_cat_latent"][cat]
        # Learning-unit specific bonus per timepoint
        # L1 strongest in M1, L2 strongest by M2, L3 strongest by M3
        timing_bonus = 0.0
        if cat == "L1" and month in ("M2", "M3"):
            timing_bonus += 0.2
        if cat == "L2" and month == "M1":
            timing_bonus -= 0.4  # not yet covered
        if cat == "L2" and month == "M3":
            timing_bonus += 0.2
        if cat == "L3" and month == "M1":
            timing_bonus -= 0.7  # barely covered
        if cat == "L3" and month == "M2":
            timing_bonus -= 0.3  # mid coverage
        for it in items:
            v = likert_score(base + timing_bonus, resp["lat_ach"], cat_lat, rng)
            row[it] = float(v)
    row["ACH-OE.1"] = gen_open_text(rng, 0.30)
    row["ACH-OE.2"] = gen_open_text(rng, 0.30)
    return row


# ---- Main --------------------------------------------------------------------

def write_csv(path: Path, columns, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main():
    rng = random.Random(SEED)
    respondents = build_respondents(rng)

    sat_rows, ach_rows = [], []
    for resp in respondents:
        for m in MONTHS:
            sat_rows.append(gen_satisfaction_row(resp, m, rng))
            ach_rows.append(gen_achievement_row(resp, m, rng))

    write_csv(OUT_SAT, SAT_COLUMNS, sat_rows)
    write_csv(OUT_ACH, ACH_COLUMNS, ach_rows)

    meta = {
        "seed": SEED,
        "version": "v3",
        "n_respondents": N,
        "timepoints": MONTHS,
        "total_rows_per_csv": N * len(MONTHS),
        "policy": {
            "respondent_latent_sd": RESPONDENT_LATENT_SD,
            "category_latent_sd": CATEGORY_LATENT_SD,
            "item_noise_sd": ITEM_NOISE_SD,
            "latent_correlation_sat_ach": LATENT_CORRELATION,
            "satisfaction_baseline_by_month": SAT_BASELINE,
            "achievement_baseline_by_month": ACH_BASELINE,
            "satisfaction_weak_category_boost": SAT_WEAK_BOOST,
            "satisfaction_weak_category_count_range": list(SAT_WEAK_CAT_PER_RESPONDENT),
            "likert_missing_rate": 0.0,
            "open_ended_missing_rate": 0.30,
        },
        "v2_to_v3_changes": [
            "Step 1 JSON sync: SAT-6.1, SAT-6.2 문장 수정 반영 (.md → .json)",
            "M2·M3 종단 확장: within-subject 24명 × 3시점 = 72행",
            "Likert 결측 0% (의도적 결측 제거, v2의 22+17 → 0+0)",
            "분포 spread: category_latent_sd 0.4→0.5, item_noise_sd 0.6→0.7",
            "만족도 5점 직선응답 차단: 응답자별 1~2개 카테고리 -0.8 boost (weak-spot)",
            "성취도 3점 집중 완화: M1=2.7 → M2=3.3 → M3=3.9 baseline slope + 학습단계별 timing_bonus",
            "인구통계 매핑표 보존: _workspace/h2/03_demographic_mapping.json 참조",
        ],
        "produced_by": "data-simulator (v3)",
        "satisfaction": {
            "csv": "02_dummy_satisfaction_v3.csv",
            "likert_items": SAT_LIKERT,
            "categories": SAT_CATEGORIES,
            "non_likert_items": SAT_EXTRA,
            "demographic_mapping_ref": "03_demographic_mapping.json#satisfaction",
        },
        "achievement": {
            "csv": "02_dummy_achievement_v3.csv",
            "likert_items": ACH_LIKERT,
            "categories": ACH_CATEGORIES,
            "non_likert_items": ACH_EXTRA,
            "demographic_mapping_ref": "03_demographic_mapping.json#achievement",
        },
    }
    OUT_META.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_SAT.name} ({len(sat_rows)} rows), "
          f"{OUT_ACH.name} ({len(ach_rows)} rows), {OUT_META.name}")


if __name__ == "__main__":
    main()
