"""Pure-Python TF-IDF cosine similarity for written-subjective (지필주관) duplicate detection.

Internal pairwise check across 10 written-subjective items (학습1 5 + 학습2 5),
plus cross-stage check against checklist L1 v2 and L2 v2 corpora.

Joint IDF corpus = (L1 v2 checklist) + (L2 v2 checklist) + (writtensubj v1)
Char n-gram weighting (bigram + trigram) given code-fragment heavy text.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC_WS = ROOT / "01_producer_writtensubj_v1.json"
SRC_L1 = ROOT / "01_producer_checklist_L1_v2.json"
SRC_L2 = ROOT / "01_producer_checklist_L2_v2.json"
OUT = ROOT / "02_review_duplicate_writtensubj_v1.json"


def load_jsonl(path):
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        items.append(json.loads(line))
    return items


items_ws = load_jsonl(SRC_WS)
items_l1 = load_jsonl(SRC_L1)
items_l2 = load_jsonl(SRC_L2)


def cl_text(it):
    c = it["criteria"]
    return " ".join([
        it["behavior_indicator"],
        c.get("상", ""),
        c.get("중", ""),
        c.get("하", ""),
    ])


def ws_text(it):
    parts = [it.get("topic", ""), it.get("code_template", "")]
    for b in it.get("blanks", []):
        parts.append(b.get("answer", ""))
        for v in b.get("acceptable_variants", []):
            parts.append(v)
    if it.get("hint"):
        parts.append(it["hint"])
    return " ".join(parts)


texts_ws = [ws_text(it) for it in items_ws]
ids_ws = [it["item_id"] for it in items_ws]
texts_l1 = [cl_text(it) for it in items_l1]
ids_l1 = [it["item_id"] for it in items_l1]
texts_l2 = [cl_text(it) for it in items_l2]
ids_l2 = [it["item_id"] for it in items_l2]

TOKEN_RE = re.compile(r"[A-Za-z0-9가-힣_]+")


def word_tokens(s):
    return [t for t in TOKEN_RE.findall(s) if len(t) >= 2]


def char_ngrams(s, n):
    s = re.sub(r"\s+", " ", s)
    s = "".join(TOKEN_RE.findall(s))
    return [s[i:i + n] for i in range(len(s) - n + 1)] if len(s) >= n else []


def tokenize(s):
    # Code-heavy: bigrams + trigrams weighted; words also kept
    return word_tokens(s) + char_ngrams(s, 2) + char_ngrams(s, 3)


all_docs = texts_ws + texts_l1 + texts_l2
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


n_ws = len(texts_ws)
n_l1 = len(texts_l1)
vecs_ws = [tfidf_vec(t) for t in all_tokens[:n_ws]]
vecs_l1 = [tfidf_vec(t) for t in all_tokens[n_ws:n_ws + n_l1]]
vecs_l2 = [tfidf_vec(t) for t in all_tokens[n_ws + n_l1:]]


def cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(w * b.get(t, 0.0) for t, w in a.items())


# --- Internal writtensubj pairwise ---
pairs = []
sims_all = []
for i in range(n_ws):
    for j in range(i + 1, n_ws):
        s = cos(vecs_ws[i], vecs_ws[j])
        sims_all.append(s)
        pairs.append((ids_ws[i], ids_ws[j], s, items_ws[i], items_ws[j]))

pairs.sort(key=lambda x: x[2], reverse=True)
max_sim = max(sims_all) if sims_all else 0.0
avg_sim = sum(sims_all) / len(sims_all) if sims_all else 0.0

THRESH = 0.85


def shared_concept_ws(ia, ib):
    ta = set(word_tokens(ia.get("topic", "")))
    tb = set(word_tokens(ib.get("topic", "")))
    common = [t for t in (ta & tb) if len(t) >= 2]
    return ", ".join(sorted(common)[:6]) if common else "n/a"


def shared_concept_cross(ia_ws, ib_cl):
    ta = set(word_tokens(ia_ws.get("topic", "")))
    tb = set(word_tokens(ib_cl.get("behavior_indicator", "")))
    common = [t for t in (ta & tb) if len(t) >= 2]
    return ", ".join(sorted(common)[:6]) if common else "n/a"


over = [(a, b, s, ia, ib) for a, b, s, ia, ib in pairs if s >= THRESH]
pairs_over = [
    {"a": a, "b": b, "similarity": round(s, 4), "shared_concept": shared_concept_ws(ia, ib)}
    for a, b, s, ia, ib in over
]


def cross_check(vecs_other, ids_other, items_other, label):
    cpairs = []
    csims = []
    for i in range(len(vecs_other)):
        for j in range(n_ws):
            s = cos(vecs_other[i], vecs_ws[j])
            csims.append(s)
            cpairs.append((ids_other[i], ids_ws[j], s, items_other[i], items_ws[j]))
    cpairs.sort(key=lambda x: x[2], reverse=True)
    cmax = max(csims) if csims else 0.0
    cavg = sum(csims) / len(csims) if csims else 0.0
    cover = [(a, b, s, ia, ib) for a, b, s, ia, ib in cpairs if s >= THRESH]
    cover_list = [
        {"a": a, "b": b, "similarity": round(s, 4),
         "shared_concept": shared_concept_cross(ib, ia)}
        for a, b, s, ia, ib in cover
    ]
    return {
        "target_other": label,
        "pair_count": len(csims),
        "cross_max_similarity": round(cmax, 4),
        "cross_avg_similarity": round(cavg, 4),
        "cross_top_5_pairs": [
            {"a": a, "b": b, "similarity": round(s, 4)} for a, b, s, _, _ in cpairs[:5]
        ],
        "pairs_over_threshold": cover_list,
    }


cross_l1 = cross_check(vecs_l1, ids_l1, items_l1, "01_producer_checklist_L1_v2.json")
cross_l2 = cross_check(vecs_l2, ids_l2, items_l2, "01_producer_checklist_L2_v2.json")

unit_dist = Counter(it["learning_unit"] for it in items_ws)
diff_dist = Counter(it["difficulty"] for it in items_ws)
lang_dist = Counter(it.get("language", "n/a") for it in items_ws)

internal_violation = len(over) > 0
cross_violation = (len(cross_l1["pairs_over_threshold"]) > 0
                   or len(cross_l2["pairs_over_threshold"]) > 0)
if not internal_violation and not cross_violation:
    verdict = "pass"
elif (any(s >= 0.90 for _, _, s, _, _ in over) or len(over) >= 3
      or cross_l1["cross_max_similarity"] >= 0.90
      or cross_l2["cross_max_similarity"] >= 0.90):
    verdict = "fail"
else:
    verdict = "conditional"

result = {
    "reviewer": "duplicate-filter",
    "target": "01_producer_writtensubj_v1.json",
    "verdict": verdict,
    "method": "tfidf-cosine (word>=2 + char-bigram + char-trigram, joint IDF over L1v2+L2v2+WSv1)",
    "threshold": THRESH,
    "max_similarity": round(max_sim, 4),
    "avg_pairwise_similarity": round(avg_sim, 4),
    "pairs_over_threshold": pairs_over,
    "top_5_pairs": [
        {"a": a, "b": b, "similarity": round(s, 4)} for a, b, s, _, _ in pairs[:5]
    ],
    "learning_unit_distribution": dict(unit_dist),
    "difficulty_distribution": dict(diff_dist),
    "language_distribution": dict(lang_dist),
    "total_items": n_ws,
    "cross_check": {
        "L1_v2": cross_l1,
        "L2_v2": cross_l2,
    },
}

OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))
