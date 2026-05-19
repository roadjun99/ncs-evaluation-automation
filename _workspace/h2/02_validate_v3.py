# -*- coding: utf-8 -*-
"""Validate v3 dummy CSVs against acceptance criteria."""
import csv
import json
import statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAT_CSV = ROOT / "02_dummy_satisfaction_v3.csv"
ACH_CSV = ROOT / "02_dummy_achievement_v3.csv"
META = json.loads((ROOT / "02_meta_v3.json").read_text(encoding="utf-8"))

EXPECTED_ROWS = 72


def read_csv(path):
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def to_float(v):
    if v == "" or v is None:
        return None
    try:
        return float(v)
    except ValueError:
        return None


def cronbach_alpha(item_lists):
    """item_lists: dict of item_id -> list[float] (same length across items)."""
    k = len(item_lists)
    if k < 2:
        return float("nan")
    # variance per item
    item_vars = [statistics.pvariance(vs) for vs in item_lists.values()]
    # total per respondent
    totals = [sum(col) for col in zip(*item_lists.values())]
    total_var = statistics.pvariance(totals)
    if total_var == 0:
        return float("nan")
    return (k / (k - 1)) * (1 - sum(item_vars) / total_var)


def pearson(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / n
    sx = (sum((x - mx) ** 2 for x in xs) / n) ** 0.5
    sy = (sum((y - my) ** 2 for y in ys) / n) ** 0.5
    if sx == 0 or sy == 0:
        return float("nan")
    return cov / (sx * sy)


# ---- Load ----
sat = read_csv(SAT_CSV)
ach = read_csv(ACH_CSV)
assert len(sat) == EXPECTED_ROWS, f"sat rows {len(sat)} != {EXPECTED_ROWS}"
assert len(ach) == EXPECTED_ROWS, f"ach rows {len(ach)} != {EXPECTED_ROWS}"

results = {}

# ---- 1. Likert missing = 0 ----
sat_items = META["satisfaction"]["likert_items"]
ach_items = META["achievement"]["likert_items"]
sat_missing = sum(1 for r in sat for it in sat_items if to_float(r[it]) is None)
ach_missing = sum(1 for r in ach for it in ach_items if to_float(r[it]) is None)
results["likert_missing"] = {"sat": sat_missing, "ach": ach_missing,
                              "pass": sat_missing == 0 and ach_missing == 0}

# ---- 2. Distribution: SAT 5-point share, ACH 3-point share ----
sat_values = [to_float(r[it]) for r in sat for it in sat_items]
ach_values = [to_float(r[it]) for r in ach for it in ach_items]
sat_share_5 = sum(1 for v in sat_values if v == 5.0) / len(sat_values)
ach_share_3 = sum(1 for v in ach_values if v == 3.0) / len(ach_values)
sat_dist = Counter(int(v) for v in sat_values)
ach_dist = Counter(int(v) for v in ach_values)
results["distribution"] = {
    "sat_5point_share": round(sat_share_5, 3),
    "sat_distribution": dict(sorted(sat_dist.items())),
    "ach_3point_share": round(ach_share_3, 3),
    "ach_distribution": dict(sorted(ach_dist.items())),
    "pass_sat_5": sat_share_5 <= 0.45,
    "pass_ach_3": ach_share_3 <= 0.35,
}

# ---- 3. Longitudinal trend M1->M2->M3 ----
def avg_by_month(rows, items):
    out = {}
    by_m = defaultdict(list)
    for r in rows:
        for it in items:
            v = to_float(r[it])
            if v is not None:
                by_m[r["month"]].append(v)
    for m, vs in by_m.items():
        out[m] = round(sum(vs) / len(vs), 3)
    return out

sat_trend = avg_by_month(sat, sat_items)
ach_trend = avg_by_month(ach, ach_items)
results["longitudinal_trend"] = {
    "sat_by_month": sat_trend,
    "ach_by_month": ach_trend,
    "pass_sat_increasing": sat_trend["M1"] < sat_trend["M2"] < sat_trend["M3"],
    "pass_ach_increasing": ach_trend["M1"] < ach_trend["M2"] < ach_trend["M3"],
}

# ---- 4. Cronbach α per category (using all 72 rows) ----
def alpha_by_category(rows, categories):
    out = {}
    for cat, items in categories.items():
        per_item = {it: [to_float(r[it]) for r in rows] for it in items}
        # Skip None: replace with mean (since 0 missing, irrelevant)
        out[cat] = round(cronbach_alpha(per_item), 3)
    return out

sat_alpha = alpha_by_category(sat, META["satisfaction"]["categories"])
ach_alpha = alpha_by_category(ach, META["achievement"]["categories"])
results["cronbach_alpha"] = {
    "satisfaction_per_category": sat_alpha,
    "achievement_per_category": ach_alpha,
    "pass": all(a >= 0.5 for a in list(sat_alpha.values()) + list(ach_alpha.values())),
}

# ---- 5. Satisfaction-achievement correlation (per-respondent mean across all rows) ----
sat_mean_per_row = {(r["respondent_id"], r["month"]):
                    sum(to_float(r[it]) for it in sat_items) / len(sat_items) for r in sat}
ach_mean_per_row = {(r["respondent_id"], r["month"]):
                    sum(to_float(r[it]) for it in ach_items) / len(ach_items) for r in ach}
keys = sorted(sat_mean_per_row.keys() & ach_mean_per_row.keys())
xs = [sat_mean_per_row[k] for k in keys]
ys = [ach_mean_per_row[k] for k in keys]
r_sa = round(pearson(xs, ys), 3)
results["sat_ach_correlation_r"] = {
    "value": r_sa,
    "pass_in_range_0.20_0.55": 0.20 <= r_sa <= 0.55,
}

# ---- 6. Demographic consistency (same respondent across M1/M2/M3) ----
demo_inconsistent = []
demo_cols = ["age_group", "gender", "education", "prior_experience"]
def check_demo(rows):
    by_id = defaultdict(list)
    for r in rows:
        by_id[r["respondent_id"]].append({c: r[c] for c in demo_cols})
    bad = []
    for rid, profiles in by_id.items():
        if any(p != profiles[0] for p in profiles):
            bad.append(rid)
    return bad

demo_bad_sat = check_demo(sat)
demo_bad_ach = check_demo(ach)
results["demographic_within_subject_consistency"] = {
    "sat_inconsistent_ids": demo_bad_sat,
    "ach_inconsistent_ids": demo_bad_ach,
    "pass": not demo_bad_sat and not demo_bad_ach,
}

# ---- 7. Straight-line responses (variance == 0 within a row) ----
def straight_line_rate(rows, items):
    n_sl = 0
    for r in rows:
        vals = [to_float(r[it]) for it in items]
        vals = [v for v in vals if v is not None]
        if len(vals) > 1 and len(set(vals)) == 1:
            n_sl += 1
    return n_sl / len(rows)

sat_sl = round(straight_line_rate(sat, sat_items), 3)
ach_sl = round(straight_line_rate(ach, ach_items), 3)
results["straight_line_rate"] = {
    "sat": sat_sl,
    "ach": ach_sl,
    "pass": sat_sl <= 0.05 and ach_sl <= 0.05,
}

# ---- Summary ----
all_pass = all([
    results["likert_missing"]["pass"],
    results["distribution"]["pass_sat_5"],
    results["distribution"]["pass_ach_3"],
    results["longitudinal_trend"]["pass_sat_increasing"],
    results["longitudinal_trend"]["pass_ach_increasing"],
    results["cronbach_alpha"]["pass"],
    results["sat_ach_correlation_r"]["pass_in_range_0.20_0.55"],
    results["demographic_within_subject_consistency"]["pass"],
    results["straight_line_rate"]["pass"],
])
results["overall_pass"] = all_pass

OUT = ROOT / "02_validate_v3.json"
OUT.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(results, ensure_ascii=False, indent=2))
