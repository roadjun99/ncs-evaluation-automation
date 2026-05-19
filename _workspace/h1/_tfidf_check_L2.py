"""Pure-Python TF-IDF cosine similarity for L2 checklist duplicate detection + cross-stage check vs L1 v2."""
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC_L2 = ROOT / "01_producer_checklist_L2_v1.json"
SRC_L1 = ROOT / "01_producer_checklist_L1_v2.json"
OUT = ROOT / "02_review_duplicate_L2_v1.json"


def load_jsonl(path):
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items


items_l2 = load_jsonl(SRC_L2)
items_l1 = load_jsonl(SRC_L1)


def combined_text(it):
    c = it["criteria"]
    return " ".join([
        it["behavior_indicator"],
        c.get("상", ""),
        c.get("중", ""),
        c.get("하", ""),
    ])


texts_l2 = [combined_text(it) for it in items_l2]
ids_l2 = [it["item_id"] for it in items_l2]
texts_l1 = [combined_text(it) for it in items_l1]
ids_l1 = [it["item_id"] for it in items_l1]

# Character n-gram tokenizer for stronger Korean similarity signal
TOKEN_RE = re.compile(r"[A-Za-z0-9가-힣]+")


def word_tokens(s):
    return [t for t in TOKEN_RE.findall(s) if len(t) >= 2]


def char_ngrams(s, n=2):
    s = re.sub(r"\s+", " ", s)
    s = "".join(TOKEN_RE.findall(s))
    return [s[i:i + n] for i in range(len(s) - n + 1)] if len(s) >= n else []


def tokenize(s):
    # Combine word tokens (>=2 chars) and char bigrams for Korean robustness
    return word_tokens(s) + char_ngrams(s, 2)


# Build joint corpus for shared IDF so cross-stage comparison is valid
all_docs = texts_l2 + texts_l1
all_tokens = [tokenize(t) for t in all_docs]

df = Counter()
for toks in all_tokens:
    for term in set(toks):
        df[term] += 1
N = len(all_tokens)


def tfidf_vec(toks):
    tf = Counter(toks)
    v = {}
    for term, c in tf.items():
        tf_w = 1.0 + math.log(c)
        idf = math.log((1 + N) / (1 + df[term])) + 1.0
        v[term] = tf_w * idf
    norm = math.sqrt(sum(w * w for w in v.values())) or 1.0
    return {t: w / norm for t, w in v.items()}


vecs_l2 = [tfidf_vec(toks) for toks in all_tokens[:len(texts_l2)]]
vecs_l1 = [tfidf_vec(toks) for toks in all_tokens[len(texts_l2):]]


def cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(w * b.get(t, 0.0) for t, w in a.items())


# --- Internal L2 pairwise ---
pairs = []
sims_all = []
for i in range(len(vecs_l2)):
    for j in range(i + 1, len(vecs_l2)):
        s = cos(vecs_l2[i], vecs_l2[j])
        sims_all.append(s)
        pairs.append((ids_l2[i], ids_l2[j], s, items_l2[i], items_l2[j]))

pairs.sort(key=lambda x: x[2], reverse=True)
max_sim = max(sims_all) if sims_all else 0.0
avg_sim = sum(sims_all) / len(sims_all) if sims_all else 0.0

THRESH = 0.85


def shared_concept(ia, ib):
    ta = set(word_tokens(ia["behavior_indicator"]))
    tb = set(word_tokens(ib["behavior_indicator"]))
    common = ta & tb
    common = [t for t in common if len(t) >= 2]
    return ", ".join(sorted(common)[:6]) if common else "n/a"


over = [(a, b, s, ia, ib) for a, b, s, ia, ib in pairs if s >= THRESH]
pairs_over = [
    {"a": a, "b": b, "similarity": round(s, 4), "shared_concept": shared_concept(ia, ib)}
    for a, b, s, ia, ib in over
]

# --- Cross-stage: L1 v2 (10) x L2 v1 (10) ---
cross_pairs = []
cross_sims = []
for i in range(len(vecs_l1)):
    for j in range(len(vecs_l2)):
        s = cos(vecs_l1[i], vecs_l2[j])
        cross_sims.append(s)
        cross_pairs.append((ids_l1[i], ids_l2[j], s, items_l1[i], items_l2[j]))

cross_pairs.sort(key=lambda x: x[2], reverse=True)
cross_max = max(cross_sims) if cross_sims else 0.0
cross_avg = sum(cross_sims) / len(cross_sims) if cross_sims else 0.0
cross_over = [(a, b, s, ia, ib) for a, b, s, ia, ib in cross_pairs if s >= THRESH]
cross_pairs_over = [
    {"a": a, "b": b, "similarity": round(s, 4), "shared_concept": shared_concept(ia, ib)}
    for a, b, s, ia, ib in cross_over
]

# --- Distributions ---
# Element mapping for L2 is not declared in producer JSON -> 'unspecified'
element_dist = {"unspecified": len(items_l2)}
category_dist = Counter(it["category"] for it in items_l2)

# --- Verdict ---
internal_violation = len(over) > 0
cross_violation = len(cross_over) > 0
if not internal_violation and not cross_violation:
    verdict = "pass"
elif (any(s >= 0.90 for _, _, s, _, _ in over) or len(over) >= 3
      or any(s >= 0.90 for _, _, s, _, _ in cross_over) or len(cross_over) >= 3):
    verdict = "fail"
else:
    verdict = "conditional"

result = {
    "reviewer": "duplicate-filter",
    "target": "01_producer_checklist_L2_v1.json",
    "verdict": verdict,
    "method": "tfidf-cosine (word>=2 + char-bigram, joint IDF over L1v2+L2v1)",
    "threshold": THRESH,
    "max_similarity": round(max_sim, 4),
    "avg_pairwise_similarity": round(avg_sim, 4),
    "pairs_over_threshold": pairs_over,
    "top_5_pairs": [
        {"a": a, "b": b, "similarity": round(s, 4)} for a, b, s, _, _ in pairs[:5]
    ],
    "element_distribution": element_dist,
    "category_distribution": dict(category_dist),
    "total_items": len(items_l2),
    "cross_check": {
        "target_other": "01_producer_checklist_L1_v2.json",
        "pair_count": len(cross_sims),
        "cross_max_similarity": round(cross_max, 4),
        "cross_avg_similarity": round(cross_avg, 4),
        "cross_top_5_pairs": [
            {"a": a, "b": b, "similarity": round(s, 4)} for a, b, s, _, _ in cross_pairs[:5]
        ],
        "pairs_over_threshold": cross_pairs_over,
    },
}

OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
