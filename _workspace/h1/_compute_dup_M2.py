"""
Duplicate / cross-similarity check for H1 M2 satisfaction items (v1).
Fallback method: word + char-bigram TF-IDF cosine (no sklearn/sbert).
Mirrors M1 reviewer methodology so scores are comparable across the longitudinal study.
"""
import json
import math
import re
import os
from collections import Counter

ROOT = os.path.dirname(os.path.abspath(__file__))
M1_PATH = os.path.join(ROOT, "01_producer_satisfaction_M1_v1.json")
M2_PATH = os.path.join(ROOT, "01_producer_satisfaction_M2_v1.json")
OUT_PATH = os.path.join(ROOT, "02_review_duplicate_satisfaction_M2_v1.json")

THRESHOLD = 0.85
REVERSE_THRESHOLD = 0.80


def load_jsonl(path):
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))
    return items


_token_re = re.compile(r"[A-Za-z0-9_]+|[가-힣]+")


def tokenize_words(text: str):
    text = text.lower()
    # split Korean blocks into 2-grams of jamo-blocks (syllables)
    out = []
    for tok in _token_re.findall(text):
        if re.match(r"^[가-힣]+$", tok):
            if len(tok) <= 2:
                out.append(tok)
            else:
                for i in range(len(tok) - 1):
                    out.append(tok[i : i + 2])
        else:
            out.append(tok)
    return out


def tokenize_charbi(text: str):
    text = re.sub(r"\s+", "", text.lower())
    return [text[i : i + 2] for i in range(len(text) - 1)]


def to_tfidf(docs_tokens):
    # sublinear tf, smoothed idf, L2-normalized
    N = len(docs_tokens)
    df = Counter()
    for toks in docs_tokens:
        for t in set(toks):
            df[t] += 1
    idf = {t: math.log((1 + N) / (1 + dfv)) + 1.0 for t, dfv in df.items()}
    vectors = []
    for toks in docs_tokens:
        tf = Counter(toks)
        vec = {}
        for t, c in tf.items():
            w = (1 + math.log(c)) * idf.get(t, 0.0)
            vec[t] = w
        # L2 normalize
        n = math.sqrt(sum(v * v for v in vec.values()))
        if n > 0:
            for k in vec:
                vec[k] /= n
        vectors.append(vec)
    return vectors


def cosine(a: dict, b: dict) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())


def combined_sim(idx_a, idx_b, vw, vc, alpha=0.5):
    return alpha * cosine(vw[idx_a], vw[idx_b]) + (1 - alpha) * cosine(vc[idx_a], vc[idx_b])


def main():
    m1 = load_jsonl(M1_PATH)
    m2 = load_jsonl(M2_PATH)

    all_items = m2 + m1  # so index 0..13 = M2, 14..27 = M1
    texts = [it["question_text"] for it in all_items]

    docs_w = [tokenize_words(t) for t in texts]
    docs_c = [tokenize_charbi(t) for t in texts]
    vw = to_tfidf(docs_w)
    vc = to_tfidf(docs_c)

    n_m2 = len(m2)
    n_m1 = len(m1)

    # ----- Internal M2 pairwise -----
    internal_pairs = []
    for i in range(n_m2):
        for j in range(i + 1, n_m2):
            s = combined_sim(i, j, vw, vc)
            internal_pairs.append(
                {
                    "item_a": m2[i]["item_id"],
                    "item_b": m2[j]["item_id"],
                    "domain_a": m2[i]["domain"],
                    "domain_b": m2[j]["domain"],
                    "similarity": round(s, 4),
                }
            )
    internal_pairs.sort(key=lambda p: -p["similarity"])
    internal_max = internal_pairs[0]["similarity"] if internal_pairs else 0.0
    internal_avg = (
        sum(p["similarity"] for p in internal_pairs) / len(internal_pairs)
        if internal_pairs
        else 0.0
    )
    internal_over = [p for p in internal_pairs if p["similarity"] >= THRESHOLD]

    # ----- Cross M2 vs M1 -----
    cross_pairs = []
    for i in range(n_m2):
        for j in range(n_m1):
            s = combined_sim(i, n_m2 + j, vw, vc)
            cross_pairs.append(
                {
                    "item_m2": m2[i]["item_id"],
                    "item_m1": m1[j]["item_id"],
                    "domain_m2": m2[i]["domain"],
                    "domain_m1": m1[j]["domain"],
                    "reverse_m2": m2[i]["reverse_coded"],
                    "reverse_m1": m1[j]["reverse_coded"],
                    "similarity": round(s, 4),
                }
            )
    cross_pairs.sort(key=lambda p: -p["similarity"])
    cross_max = cross_pairs[0]["similarity"] if cross_pairs else 0.0
    cross_avg = (
        sum(p["similarity"] for p in cross_pairs) / len(cross_pairs)
        if cross_pairs
        else 0.0
    )
    cross_over = [p for p in cross_pairs if p["similarity"] >= THRESHOLD]

    # ----- Same-domain longitudinal counterparts (intended paraphrase pairs) -----
    domain_groups_m1 = {}
    for it in m1:
        domain_groups_m1.setdefault(it["domain"], []).append(it)
    domain_groups_m2 = {}
    for it in m2:
        domain_groups_m2.setdefault(it["domain"], []).append(it)

    # explicit intended counterpart pairs (by ordering within domain + reverse flag)
    intended_pairs_def = [
        ("SS-015", "SS-001"),  # 진행방식 정문항-1 (실무 중심 수업)
        ("SS-016", "SS-002"),  # 진행방식 정문항-2 (라이브 시연)
        ("SS-017", "SS-003"),  # 진행방식 역문항 (강의·실습 비율 치우침)
        ("SS-018", "SS-004"),  # 난이도 정문항-1 (사전지식 적합)
        ("SS-019", "SS-005"),  # 난이도 정문항-2 (과제 수행가능)
        ("SS-020", "SS-006"),  # 난이도 역문항 (진도 속도)
        ("SS-021", "SS-007"),  # 소통 정문항-1 (교강사 질문·피드백)
        ("SS-022", "SS-008"),  # 소통 정문항-2 (동료 협업)
        ("SS-023", "SS-009"),  # 소통 역문항 (답변 지연)
        ("SS-024", "SS-010"),  # 피드백 정문항 (체크리스트 구체성)
        ("SS-026", "SS-012"),  # 피드백 역문항 (두루뭉술)
        ("SS-027", "SS-013"),  # 개방형 도움된 활동
        ("SS-028", "SS-014"),  # 개방형 개선점
        # SS-025(지필 피드백)는 M1에 직접 대응 없음 — 신규 항목
        # SS-011(과제 즉시성)도 M2에 직접 대응 없음
    ]
    intended_pairs_result = []
    for a, b in intended_pairs_def:
        sim = next(
            (
                p["similarity"]
                for p in cross_pairs
                if (p["item_m2"] == a and p["item_m1"] == b)
            ),
            None,
        )
        intended_pairs_result.append(
            {
                "item_m2": a,
                "item_m1": b,
                "similarity": sim,
                "in_band_0.5_0.85": (sim is not None and 0.5 <= sim < 0.85),
                "below_band": (sim is not None and sim < 0.5),
                "above_band": (sim is not None and sim >= 0.85),
            }
        )

    # SS-025 — confirm no M1 counterpart, capture its max cross
    ss025_cross = [p for p in cross_pairs if p["item_m2"] == "SS-025"]
    ss025_cross.sort(key=lambda p: -p["similarity"])
    ss025_max = ss025_cross[0] if ss025_cross else None

    # ----- Internal domain diversity (M2) -----
    domain_diversity = {}
    for dom, items in domain_groups_m2.items():
        ids = [it["item_id"] for it in items]
        sims = []
        for ii in range(len(ids)):
            for jj in range(ii + 1, len(ids)):
                a, b = ids[ii], ids[jj]
                s = next(
                    p["similarity"]
                    for p in internal_pairs
                    if (p["item_a"] == a and p["item_b"] == b)
                    or (p["item_a"] == b and p["item_b"] == a)
                )
                sims.append(s)
        domain_diversity[dom] = {
            "n_items": len(ids),
            "n_pairs": len(sims),
            "min": round(min(sims), 4) if sims else None,
            "max": round(max(sims), 4) if sims else None,
            "avg": round(sum(sims) / len(sims), 4) if sims else None,
            "items": ids,
        }

    # ----- Reverse-item independence (M2 internal) -----
    reverse_independence = []
    reverse_targets = [
        ("SS-017", "수업진행방식", ["SS-015", "SS-016"]),
        ("SS-020", "수업난이도", ["SS-018", "SS-019"]),
        ("SS-023", "학습자소통", ["SS-021", "SS-022"]),
        ("SS-026", "피드백품질", ["SS-024", "SS-025"]),
    ]
    for rid, dom, peers in reverse_targets:
        sims = []
        for peer in peers:
            s = next(
                p["similarity"]
                for p in internal_pairs
                if (p["item_a"] == rid and p["item_b"] == peer)
                or (p["item_a"] == peer and p["item_b"] == rid)
            )
            sims.append(s)
        reverse_independence.append(
            {
                "reverse_item": rid,
                "domain": dom,
                "compared_with": peers,
                "similarities": [round(s, 4) for s in sims],
                "max_similarity": round(max(sims), 4),
                "independent": max(sims) < REVERSE_THRESHOLD,
            }
        )

    # ----- Verdict -----
    verdict = "pass" if (not internal_over and not cross_over) else "fail"

    # band stats for intended pairs
    intended_sims = [
        x["similarity"] for x in intended_pairs_result if x["similarity"] is not None
    ]
    band_in = sum(1 for s in intended_sims if 0.5 <= s < 0.85)
    band_below = sum(1 for s in intended_sims if s < 0.5)
    band_above = sum(1 for s in intended_sims if s >= 0.85)

    out = {
        "reviewer": "duplicate-filter",
        "target": "01_producer_satisfaction_M2_v1.json",
        "cross_check_against": "01_producer_satisfaction_M1_v1.json",
        "verdict": verdict,
        "method": "tfidf-cosine",
        "method_detail": "word(jamo-bigram for Hangul) + char-bigram TF-IDF (sublinear tf, smoothed idf, L2-normalized), cosine similarity, combined 0.5/0.5. sentence-transformers 미설치 환경 폴백 — severity 한 단계 보수적으로 해석.",
        "threshold": THRESHOLD,
        "reverse_threshold": REVERSE_THRESHOLD,
        "n_items_M2": n_m2,
        "n_pairs_internal": len(internal_pairs),
        "n_pairs_cross": len(cross_pairs),
        "internal_max_sim": round(internal_max, 4),
        "internal_avg_sim": round(internal_avg, 4),
        "internal_pairs_over_threshold": internal_over,
        "internal_top5": internal_pairs[:5],
        "cross_max_sim_M1": round(cross_max, 4),
        "cross_avg_sim_M1": round(cross_avg, 4),
        "cross_pairs_over_threshold": cross_over,
        "cross_top5": cross_pairs[:5],
        "intended_longitudinal_pairs": intended_pairs_result,
        "intended_band_stats": {
            "total_intended": len(intended_pairs_def),
            "in_band_0.5_to_0.85": band_in,
            "below_0.5": band_below,
            "above_or_equal_0.85": band_above,
        },
        "ss025_neutral_check": {
            "item": "SS-025",
            "rationale": "M1에 대응 항목 없음(지필평가 채점 피드백 신규)",
            "max_cross_with_M1": ss025_max,
            "top3_cross_M1": ss025_cross[:3],
        },
        "domain_internal_diversity": domain_diversity,
        "reverse_independence": reverse_independence,
        "reverse_max_similarity": round(
            max(r["max_similarity"] for r in reverse_independence), 4
        ),
        "summary": {
            "total_items": n_m2,
            "internal_duplicate_count": len(internal_over),
            "cross_duplicate_count": len(cross_over),
            "all_internal_under_threshold": len(internal_over) == 0,
            "all_cross_under_threshold": len(cross_over) == 0,
            "all_reverse_independent": all(
                r["independent"] for r in reverse_independence
            ),
        },
    }

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("OK", OUT_PATH)
    print("internal_max", out["internal_max_sim"], "cross_max", out["cross_max_sim_M1"])
    print("intended pairs:")
    for p in intended_pairs_result:
        print(" ", p)


if __name__ == "__main__":
    main()
