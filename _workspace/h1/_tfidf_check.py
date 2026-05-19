"""Pure-Python TF-IDF cosine similarity for L1 checklist duplicate detection."""
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "01_producer_checklist_L1_v1.json"
OUT = ROOT / "02_review_duplicate_L1_v1.json"

# --- Load JSONL ---
items = []
for line in SRC.read_text(encoding="utf-8").splitlines():
    line = line.strip()
    if not line:
        continue
    items.append(json.loads(line))

# --- Combined text per item: behavior_indicator + 상/중/하 ---
def combined_text(it):
    c = it["criteria"]
    return " ".join([
        it["behavior_indicator"],
        c.get("상", ""),
        c.get("중", ""),
        c.get("하", ""),
    ])

texts = [combined_text(it) for it in items]
ids = [it["item_id"] for it in items]

# --- Simple Korean-friendly tokenizer: keep Hangul, Latin, digits ---
TOKEN_RE = re.compile(r"[A-Za-z0-9가-힣]+")

def tokenize(s):
    return [t for t in TOKEN_RE.findall(s) if len(t) >= 2]

docs_tokens = [tokenize(t) for t in texts]

# --- Build vocabulary, df ---
df = Counter()
for toks in docs_tokens:
    for term in set(toks):
        df[term] += 1
N = len(docs_tokens)

# --- TF-IDF vectors (sublinear tf, smooth idf) ---
def tfidf_vec(toks):
    tf = Counter(toks)
    v = {}
    for term, c in tf.items():
        tf_w = 1.0 + math.log(c)
        idf = math.log((1 + N) / (1 + df[term])) + 1.0
        v[term] = tf_w * idf
    # L2 normalize
    norm = math.sqrt(sum(w * w for w in v.values())) or 1.0
    return {t: w / norm for t, w in v.items()}

vecs = [tfidf_vec(toks) for toks in docs_tokens]

def cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(w * b.get(t, 0.0) for t, w in a.items())

# --- Pairwise similarity ---
pairs = []
sims_all = []
for i in range(N):
    for j in range(i + 1, N):
        s = cos(vecs[i], vecs[j])
        sims_all.append(s)
        pairs.append((ids[i], ids[j], s, items[i], items[j]))

pairs.sort(key=lambda x: x[2], reverse=True)
max_sim = max(sims_all) if sims_all else 0.0
avg_sim = sum(sims_all) / len(sims_all) if sims_all else 0.0

THRESH = 0.85
over = [(a, b, s, ia, ib) for a, b, s, ia, ib in pairs if s >= THRESH]

def shared_concept(ia, ib):
    ta = set(tokenize(ia["behavior_indicator"]))
    tb = set(tokenize(ib["behavior_indicator"]))
    common = ta & tb
    common = [t for t in common if len(t) >= 2]
    return ", ".join(sorted(common)[:6]) if common else "n/a"

pairs_over = [
    {"a": a, "b": b, "similarity": round(s, 4), "shared_concept": shared_concept(ia, ib)}
    for a, b, s, ia, ib in over
]

# --- Element distribution: NCS suffix .1 only here, infer 1.1/1.2/1.3 by category mapping ---
# Mapping: category -> element (per L1 design)
#   설계서_기획_도출 -> 1.1 (요구사항 분석/설계) 및 1.2 (시스템 구조)
#   오류_식별_수정 -> 1.3 (오류 처리)
# We'll classify via behavior keywords
def element_of(it):
    bi = it["behavior_indicator"]
    cat = it["category"]
    if cat == "오류_식별_수정":
        return "1.3"
    # 설계서_기획_도출 내부에서 요구사항 vs 구조/모듈/순서도 구분
    if any(k in bi for k in ["요구사항", "입력 명세", "입력 항목"]):
        return "1.1"
    return "1.2"

element_dist = Counter(element_of(it) for it in items)
category_dist = Counter(it["category"] for it in items)

# --- Verdict ---
if len(over) == 0:
    verdict = "pass"
elif any(s >= 0.90 for _, _, s, _, _ in over) or len(over) >= 3:
    verdict = "fail"
else:
    verdict = "conditional"

result = {
    "reviewer": "duplicate-filter",
    "target": "01_producer_checklist_L1_v1.json",
    "verdict": verdict,
    "method": "tfidf-cosine",
    "threshold": THRESH,
    "max_similarity": round(max_sim, 4),
    "avg_pairwise_similarity": round(avg_sim, 4),
    "pairs_over_threshold": pairs_over,
    "top_5_pairs": [
        {"a": a, "b": b, "similarity": round(s, 4)} for a, b, s, _, _ in pairs[:5]
    ],
    "element_distribution": dict(element_dist),
    "category_distribution": dict(category_dist),
    "total_items": N,
}

OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
