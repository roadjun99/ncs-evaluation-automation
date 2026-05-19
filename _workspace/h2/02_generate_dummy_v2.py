"""
H2 Step 2 — Dummy data generator v2
Producer: data-simulator (재호출 v2)
보정 정책 (data-quality-reviewer 제안):
- 잠재 상관 (만족도↔성취도) 0.30 → 0.55
- 카테고리 수준 잠재 SD 신규 0.4
- 문항 수준 노이즈 SD 0.45 → 0.6
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import norm

# ====================================================================
SEED = 2026
N = 24
MISSING_RATE = 0.05
LATENT_CORRELATION = 0.55      # 0.30 → 0.55
RESP_LATENT_SD = 1.0
CAT_LATENT_SD = 0.4            # 신규
ITEM_NOISE_SD = 0.6            # 0.45 → 0.6
WORKSPACE = Path(__file__).parent

np.random.seed(SEED)

# ====================================================================
# 응답자 메타데이터 (v1과 동일 분포로 재생성 — seed 같으므로 동일)
respondent_ids = [f"R{i:03d}" for i in range(1, N + 1)]
age_groups = np.random.choice(["20대", "30대", "40대"], N, p=[0.5, 0.3, 0.2])
genders = np.random.choice(["남성", "여성"], N, p=[0.6, 0.4])
educations = np.random.choice(
    ["전문대졸", "대졸", "대학원 이상"], N, p=[0.3, 0.55, 0.15]
)
prior_experiences = np.random.choice(
    ["없음", "6개월 미만", "6개월~2년", "2년 이상"], N, p=[0.30, 0.30, 0.25, 0.15]
)

# ====================================================================
# 응답자 잠재 (만족도·성취도 상관 0.55)
z_resp_sat = np.random.normal(0, RESP_LATENT_SD, N)
noise_resp = np.random.normal(0, 1, N)
z_resp_ach = (
    LATENT_CORRELATION * z_resp_sat
    + np.sqrt(1 - LATENT_CORRELATION ** 2) * noise_resp
)

# ====================================================================
# 카테고리 정의
SAT_CATEGORIES = {
    1: ["SAT-1.1", "SAT-1.2", "SAT-1.3"],   # 전반
    2: ["SAT-2.1", "SAT-2.2", "SAT-2.3"],   # 수업 진행
    3: ["SAT-3.1", "SAT-3.2", "SAT-3.3"],   # 난이도
    4: ["SAT-4.1", "SAT-4.2", "SAT-4.3"],   # 소통
    5: ["SAT-5.1", "SAT-5.2", "SAT-5.3"],   # 피드백
    6: ["SAT-6.1", "SAT-6.2", "SAT-6.3"],   # 평가 적절성
}
ACH_CATEGORIES = {
    "L1": ["ACH-L1.1", "ACH-L1.2", "ACH-L1.3"],
    "L2": ["ACH-L2.1", "ACH-L2.2", "ACH-L2.3"],
    "L3": ["ACH-L3.1", "ACH-L3.2", "ACH-L3.3"],
    "INT": ["ACH-INT.1", "ACH-INT.2"],
    "EV": ["ACH-EV.1", "ACH-EV.2", "ACH-EV.3"],
}

# 카테고리별 응답자 효과 (응답자 × 카테고리)
z_resp_cat_sat = np.random.normal(0, CAT_LATENT_SD, (N, len(SAT_CATEGORIES)))
z_resp_cat_ach = np.random.normal(0, CAT_LATENT_SD, (N, len(ACH_CATEGORIES)))

# ====================================================================
def to_likert_satisfaction(z):
    """우편향 6:3:1, cdf 컷오프 [0.02, 0.10, 0.40, 0.70]"""
    p = norm.cdf(z)
    if p >= 0.70: return 5
    if p >= 0.40: return 4
    if p >= 0.10: return 3
    if p >= 0.02: return 2
    return 1

def to_likert_achievement(z):
    """상중하 2:5:3, cdf 컷오프 [0.05, 0.30, 0.80, 0.95]"""
    p = norm.cdf(z)
    if p >= 0.95: return 5
    if p >= 0.80: return 4
    if p >= 0.30: return 3
    if p >= 0.05: return 2
    return 1

# ====================================================================
# 만족도 생성
sat_responses = {}
sat_items_ordered = []
for cat_idx, (cat_no, items) in enumerate(SAT_CATEGORIES.items()):
    for item in items:
        sat_items_ordered.append(item)
        item_noise = np.random.normal(0, ITEM_NOISE_SD, N)
        z_item = z_resp_sat + z_resp_cat_sat[:, cat_idx] + item_noise
        sat_responses[item] = [to_likert_satisfaction(z) for z in z_item]

sat_df = pd.DataFrame(sat_responses).astype(float)

total_cells = N * len(sat_items_ordered)
n_missing = int(round(total_cells * MISSING_RATE))
missing_flat = np.random.choice(total_cells, n_missing, replace=False)
missing_positions_sat = []
for idx in missing_flat:
    r, c = divmod(idx, len(sat_items_ordered))
    sat_df.iat[r, c] = np.nan
    missing_positions_sat.append({"respondent_idx": int(r), "item": sat_items_ordered[c]})

sat_df.insert(0, "respondent_id", respondent_ids)
sat_df.insert(1, "month", "M1")
sat_df.insert(2, "age_group", age_groups)
sat_df.insert(3, "gender", genders)
sat_df.insert(4, "education", educations)
sat_df.insert(5, "prior_experience", prior_experiences)

likert_means = sat_df[sat_items_ordered].mean(axis=1, skipna=True)
sat_df["SAT-7.1"] = np.where(likert_means >= 3.5, "예", "아니오")
sat_df["SAT-7.2"] = [
    "구체적 피드백" if r == "예" else "난이도 편차" for r in sat_df["SAT-7.1"]
]
sat_df["SAT-8.1"] = "(자유서술 — 더미)"
sat_df["SAT-8.2"] = "(자유서술 — 더미)"

priorities = ["수업 진행 방식", "수업 난이도", "학습자 소통", "피드백 품질", "평가 방식", "학습 자료/콘텐츠"]
sat_df["SAT-10.1"] = [
    ";".join(np.random.choice(priorities, 3, replace=False).tolist())
    for _ in range(N)
]

oe_missing_idx = np.random.choice(N, int(N * 0.30), replace=False)
sat_df.loc[oe_missing_idx, "SAT-8.2"] = np.nan

# ====================================================================
# 성취도 생성
ach_responses = {}
ach_items_ordered = []
for cat_idx, (cat_name, items) in enumerate(ACH_CATEGORIES.items()):
    for item in items:
        ach_items_ordered.append(item)
        item_noise = np.random.normal(0, ITEM_NOISE_SD, N)
        z_item = z_resp_ach + z_resp_cat_ach[:, cat_idx] + item_noise
        ach_responses[item] = [to_likert_achievement(z) for z in z_item]

ach_df = pd.DataFrame(ach_responses).astype(float)

total_cells_ach = N * len(ach_items_ordered)
n_missing_ach = int(round(total_cells_ach * MISSING_RATE))
missing_flat_ach = np.random.choice(total_cells_ach, n_missing_ach, replace=False)
missing_positions_ach = []
for idx in missing_flat_ach:
    r, c = divmod(idx, len(ach_items_ordered))
    ach_df.iat[r, c] = np.nan
    missing_positions_ach.append(
        {"respondent_idx": int(r), "item": ach_items_ordered[c]}
    )

ach_df.insert(0, "respondent_id", respondent_ids)
ach_df.insert(1, "month", "M1")
ach_df.insert(2, "age_group", age_groups)
ach_df.insert(3, "gender", genders)
ach_df.insert(4, "education", educations)
ach_df.insert(5, "prior_experience", prior_experiences)

ach_df["ACH-OE.1"] = "(자유서술 — 더미)"
ach_df["ACH-OE.2"] = "(자유서술 — 더미)"
oe_missing_idx_ach = np.random.choice(N, int(N * 0.30), replace=False)
ach_df.loc[oe_missing_idx_ach, "ACH-OE.2"] = np.nan

# ====================================================================
# 저장
sat_path = WORKSPACE / "02_dummy_satisfaction_v2.csv"
ach_path = WORKSPACE / "02_dummy_achievement_v2.csv"
sat_df.to_csv(sat_path, index=False, encoding="utf-8-sig")
ach_df.to_csv(ach_path, index=False, encoding="utf-8-sig")

meta = {
    "seed": SEED,
    "version": "v2",
    "n_respondents": N,
    "missing_rate_target": MISSING_RATE,
    "policy": {
        "latent_correlation": LATENT_CORRELATION,
        "respondent_latent_sd": RESP_LATENT_SD,
        "category_latent_sd": CAT_LATENT_SD,
        "item_noise_sd": ITEM_NOISE_SD,
    },
    "produced_by": "data-simulator (v2 재호출)",
    "satisfaction": {
        "csv": sat_path.name,
        "likert_items": sat_items_ordered,
        "categories": {str(k): v for k, v in SAT_CATEGORIES.items()},
        "n_missing_injected": n_missing,
    },
    "achievement": {
        "csv": ach_path.name,
        "likert_items": ach_items_ordered,
        "categories": ACH_CATEGORIES,
        "n_missing_injected": n_missing_ach,
    },
}
with open(WORKSPACE / "02_meta_v2.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)

# ====================================================================
# 검증 출력 (ASCII only)
def dist(df, items):
    vals = df[items].stack().dropna().astype(int)
    s = vals.value_counts(normalize=True).sort_index()
    return {int(k): round(float(v), 3) for k, v in s.items()}

def cronbach(df, items):
    sub = df[items].dropna()
    k = len(items)
    if len(sub) < 2 or k < 2:
        return None
    item_var = sub.var(axis=0, ddof=1).sum()
    total_var = sub.sum(axis=1).var(ddof=1)
    return (k / (k - 1)) * (1 - item_var / total_var)

sat_mean = sat_df[sat_items_ordered].mean(axis=1, skipna=True)
ach_mean = ach_df[ach_items_ordered].mean(axis=1, skipna=True)
r_p = float(sat_mean.corr(ach_mean))
r_s = float(sat_mean.corr(ach_mean, method="spearman"))

sat_sd = sat_df[sat_items_ordered].std(axis=1, skipna=True)
ach_sd = ach_df[ach_items_ordered].std(axis=1, skipna=True)

sd_v2 = dist(sat_df, sat_items_ordered)
ad_v2 = dist(ach_df, ach_items_ordered)

print("=" * 60)
print(f"v2 SEED={SEED}  N={N}")
print(f"Policy: r_latent={LATENT_CORRELATION}, cat_sd={CAT_LATENT_SD}, item_sd={ITEM_NOISE_SD}")
print("=" * 60)
print(f"Sat dist: {sd_v2}")
print(f"  Sat 4+5 = {sd_v2.get(4,0)+sd_v2.get(5,0):.3f} (target 0.60)")
print(f"Ach dist: {ad_v2}")
print(f"  Ach 4+5 = {ad_v2.get(4,0)+ad_v2.get(5,0):.3f} (target 0.20)")
print(f"Pearson r(sat,ach)  = {r_p:.3f} (target 0.20~0.40)")
print(f"Spearman r(sat,ach) = {r_s:.3f}")
print(f"Cronbach a (sat) = {cronbach(sat_df, sat_items_ordered):.3f} (target 0.70~0.92)")
print(f"Cronbach a (ach) = {cronbach(ach_df, ach_items_ordered):.3f}")
print(f"Missing (sat): {sat_df[sat_items_ordered].isna().mean().mean():.3f}")
print(f"Missing (ach): {ach_df[ach_items_ordered].isna().mean().mean():.3f}")
print(f"Straight-lining (sat, SD<0.3): {(sat_sd<0.3).sum()}/{N}")
print(f"Straight-lining (ach, SD<0.3): {(ach_sd<0.3).sum()}/{N}")
