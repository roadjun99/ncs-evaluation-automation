"""
H2 Step 2 — Dummy data generator
Producer: data-simulator
Skill: dummy-data-generation

Policy:
- seed = 2026 (재현성 보장)
- n = 24 (수강 13명·표본 30명 가정·응답률 80%)
- 만족도 Likert 우편향 6:3:1 (4·5점 ≈60%, 3점 ≈30%, 1·2점 ≈10%)
- 성취도 Likert 상중하 2:5:3 (4·5점 ≈20%, 3점 ≈50%, 1·2점 ≈30%)
- 결측 5%
- 만족도-성취도 잠재 상관 r ≈ 0.3 (피어슨)
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import norm

# ====================================================================
# 1. 정책 파라미터
# ====================================================================
SEED = 2026
N = 24
MISSING_RATE = 0.05
TARGET_CORRELATION = 0.3
WORKSPACE = Path(__file__).parent

np.random.seed(SEED)

# ====================================================================
# 2. 응답자 메타데이터 (만족도·성취도 공통)
# ====================================================================
respondent_ids = [f"R{i:03d}" for i in range(1, N + 1)]
age_groups = np.random.choice(
    ["20대", "30대", "40대"], N, p=[0.5, 0.3, 0.2]
)
genders = np.random.choice(["남성", "여성"], N, p=[0.6, 0.4])
educations = np.random.choice(
    ["전문대졸", "대졸", "대학원 이상"], N, p=[0.3, 0.55, 0.15]
)
prior_experiences = np.random.choice(
    ["없음", "6개월 미만", "6개월~2년", "2년 이상"],
    N,
    p=[0.30, 0.30, 0.25, 0.15],
)

# ====================================================================
# 3. 잠재 점수 (만족도·성취도 간 상관 r ≈ 0.3)
# ====================================================================
z_sat = np.random.normal(0, 1, N)
noise = np.random.normal(0, 1, N)
z_ach = TARGET_CORRELATION * z_sat + np.sqrt(1 - TARGET_CORRELATION ** 2) * noise


# ====================================================================
# 4. 잠재값 → Likert 변환 (분포 비율 매칭)
# ====================================================================
def to_likert_satisfaction(z):
    """만족도 6:3:1 우편향. CDF 컷오프 [0.02, 0.10, 0.40, 0.70]."""
    p = norm.cdf(z)
    if p >= 0.70:
        return 5
    if p >= 0.40:
        return 4
    if p >= 0.10:
        return 3
    if p >= 0.02:
        return 2
    return 1


def to_likert_achievement(z):
    """성취도 상중하 2:5:3. CDF 컷오프 [0.05, 0.30, 0.80, 0.95]."""
    p = norm.cdf(z)
    if p >= 0.95:
        return 5
    if p >= 0.80:
        return 4
    if p >= 0.30:
        return 3
    if p >= 0.05:
        return 2
    return 1


# ====================================================================
# 5. 만족도 데이터 생성 (Likert 18개)
# ====================================================================
sat_items = [f"SAT-{i}.{j}" for i in [1, 2, 3, 4, 5, 6] for j in [1, 2, 3]]

sat_responses = {}
for item in sat_items:
    item_noise = np.random.normal(0, 0.45, N)
    z_item = z_sat + item_noise
    sat_responses[item] = [to_likert_satisfaction(z) for z in z_item]

sat_df = pd.DataFrame(sat_responses).astype(float)

# 결측 5% 무작위 주입 (Likert 셀에 한정)
total_cells = N * len(sat_items)
n_missing = int(round(total_cells * MISSING_RATE))
missing_flat = np.random.choice(total_cells, n_missing, replace=False)
missing_positions_sat = []
for idx in missing_flat:
    r, c = divmod(idx, len(sat_items))
    sat_df.iat[r, c] = np.nan
    missing_positions_sat.append({"respondent_idx": int(r), "item": sat_items[c]})

# 메타 컬럼
sat_df.insert(0, "respondent_id", respondent_ids)
sat_df.insert(1, "month", "M1")
sat_df.insert(2, "age_group", age_groups)
sat_df.insert(3, "gender", genders)
sat_df.insert(4, "education", educations)
sat_df.insert(5, "prior_experience", prior_experiences)

# 부가 컬럼
likert_means = sat_df[sat_items].mean(axis=1, skipna=True)
sat_df["SAT-7.1"] = np.where(likert_means >= 3.5, "예", "아니오")
sat_df["SAT-7.2"] = [
    "구체적 피드백" if r == "예" else "난이도 편차"
    for r in sat_df["SAT-7.1"]
]
sat_df["SAT-8.1"] = "(자유서술 — 더미)"
sat_df["SAT-8.2"] = "(자유서술 — 더미)"

priorities = [
    "수업 진행 방식",
    "수업 난이도",
    "학습자 소통",
    "피드백 품질",
    "평가 방식",
    "학습 자료/콘텐츠",
]
sat_df["SAT-10.1"] = [
    ";".join(np.random.choice(priorities, 3, replace=False).tolist())
    for _ in range(N)
]

# 자유서술 결측 30% (시트 가정)
oe_missing_idx = np.random.choice(N, int(N * 0.30), replace=False)
sat_df.loc[oe_missing_idx, "SAT-8.2"] = np.nan

# ====================================================================
# 6. 성취도 데이터 생성 (Likert 14개)
# ====================================================================
ach_items_likert = (
    ["ACH-L1.1", "ACH-L1.2", "ACH-L1.3"]
    + ["ACH-L2.1", "ACH-L2.2", "ACH-L2.3"]
    + ["ACH-L3.1", "ACH-L3.2", "ACH-L3.3"]
    + ["ACH-INT.1", "ACH-INT.2"]
    + ["ACH-EV.1", "ACH-EV.2", "ACH-EV.3"]
)

ach_responses = {}
for item in ach_items_likert:
    item_noise = np.random.normal(0, 0.45, N)
    z_item = z_ach + item_noise
    ach_responses[item] = [to_likert_achievement(z) for z in z_item]

ach_df = pd.DataFrame(ach_responses).astype(float)

total_cells_ach = N * len(ach_items_likert)
n_missing_ach = int(round(total_cells_ach * MISSING_RATE))
missing_flat_ach = np.random.choice(total_cells_ach, n_missing_ach, replace=False)
missing_positions_ach = []
for idx in missing_flat_ach:
    r, c = divmod(idx, len(ach_items_likert))
    ach_df.iat[r, c] = np.nan
    missing_positions_ach.append(
        {"respondent_idx": int(r), "item": ach_items_likert[c]}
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
# 7. 저장
# ====================================================================
sat_path = WORKSPACE / "02_dummy_satisfaction_v1.csv"
ach_path = WORKSPACE / "02_dummy_achievement_v1.csv"
sat_df.to_csv(sat_path, index=False, encoding="utf-8-sig")
ach_df.to_csv(ach_path, index=False, encoding="utf-8-sig")

# ====================================================================
# 8. 메타 JSON (재현성·검증용)
# ====================================================================
meta = {
    "seed": SEED,
    "n_respondents": N,
    "missing_rate_target": MISSING_RATE,
    "correlation_target_latent": TARGET_CORRELATION,
    "produced_by": "data-simulator",
    "skill": "dummy-data-generation",
    "satisfaction": {
        "csv": sat_path.name,
        "likert_items": sat_items,
        "distribution_target": {"5": 0.30, "4": 0.30, "3": 0.30, "2": 0.08, "1": 0.02},
        "n_missing_injected": n_missing,
        "missing_positions": missing_positions_sat,
    },
    "achievement": {
        "csv": ach_path.name,
        "likert_items": ach_items_likert,
        "distribution_target": {"5": 0.05, "4": 0.15, "3": 0.50, "2": 0.25, "1": 0.05},
        "n_missing_injected": n_missing_ach,
        "missing_positions": missing_positions_ach,
    },
    "shared_metadata_columns": [
        "respondent_id",
        "month",
        "age_group",
        "gender",
        "education",
        "prior_experience",
    ],
}

with open(WORKSPACE / "02_meta_v1.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)

# ====================================================================
# 9. 즉시 분포·상관 확인 출력
# ====================================================================
def dist_pct(values):
    s = pd.Series(values).dropna().astype(int).value_counts(normalize=True).sort_index()
    return {int(k): round(float(v), 3) for k, v in s.items()}


sat_flat = sat_df[sat_items].values.flatten()
ach_flat = ach_df[ach_items_likert].values.flatten()

print("=" * 60)
print(f"SEED={SEED}  N={N}")
print(f"Satisfaction CSV: {sat_path}")
print(f"Achievement CSV : {ach_path}")
print(f"Meta JSON       : {WORKSPACE / '02_meta_v1.json'}")
print("=" * 60)
print(f"Satisfaction Likert 분포 (전체): {dist_pct(sat_flat)}")
print(f"  target 5:4:3:2:1 = 0.30:0.30:0.30:0.08:0.02 (우편향 6:3:1)")
print(f"Achievement Likert 분포 (전체): {dist_pct(ach_flat)}")
print(f"  target 5:4:3:2:1 = 0.05:0.15:0.50:0.25:0.05 (상중하 2:5:3)")
print(f"결측률 (만족도 Likert): {sat_df[sat_items].isna().mean().mean():.3f}")
print(f"결측률 (성취도 Likert): {ach_df[ach_items_likert].isna().mean().mean():.3f}")

# 만족도-성취도 응답자별 평균 상관
sat_mean = sat_df[sat_items].mean(axis=1, skipna=True)
ach_mean = ach_df[ach_items_likert].mean(axis=1, skipna=True)
r = float(sat_mean.corr(ach_mean))
print(f"응답자별 만족도-성취도 평균 상관 r = {r:.3f} (target ≈ 0.3)")
