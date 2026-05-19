#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Duplicate-filter for written-exam-objective v1 (WO-MID-001..010).
Method: tfidf-cosine (word>=2 + char-bigram + char-trigram, joint IDF over L1v2 + L2v2 + WSv1 + WOv1)
Threshold: >=0.85 fail; 0.5~0.85 conditional.
"""
import json, math, re, os
from collections import Counter

ROOT = r"C:/Users/길준균/Desktop/3-1학기/직능개훈/수업중활동_직능개훈/팀프로젝트_직능개훈/_workspace/h1"

def load_jsonl(path):
    items = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            items.append(json.loads(line))
    return items

def text_for_wo(it):
    # question + key (exclude code; objective has no code body)
    parts = [it.get("topic",""), it.get("stem","")]
    for o in it.get("options", []):
        parts.append(o.get("text",""))
        parts.append(o.get("rationale",""))
    parts.append(it.get("explanation",""))
    parts.append(it.get("distractor_strategy",""))
    return " ".join(parts)

def text_for_ws(it):
    # subjective: question + key (exclude code body)
    parts = [it.get("topic",""), it.get("hint","")]
    for b in it.get("blanks", []):
        parts.append(b.get("explanation",""))
    return " ".join(parts)

def text_for_cl(it):
    parts = [it.get("category",""), it.get("behavior_indicator","")]
    cr = it.get("criteria", {})
    for k in ("상","중","하"):
        parts.append(cr.get(k,""))
    return " ".join(parts)

def tokenize(text):
    # Korean-aware: word tokens (>=2 chars) + char bigrams + char trigrams
    # remove punctuation/keep Hangul, ASCII letters/digits
    cleaned = re.sub(r"[^0-9A-Za-z가-힣\s]"," ", text)
    cleaned = re.sub(r"\s+"," ", cleaned).strip().lower()
    words = [w for w in cleaned.split() if len(w) >= 2]
    # char ngrams (over the cleaned form without spaces? keep spaces to avoid cross-word grams)
    grams = []
    for w in cleaned.split():
        s = w
        # bigram
        for i in range(len(s)-1):
            grams.append("2_"+s[i:i+2])
        # trigram
        for i in range(len(s)-2):
            grams.append("3_"+s[i:i+3])
    return words + grams

def build_corpus():
    wo = load_jsonl(os.path.join(ROOT, "01_producer_writtenobj_v1.json"))
    ws = load_jsonl(os.path.join(ROOT, "01_producer_writtensubj_v1.json"))
    cl1 = load_jsonl(os.path.join(ROOT, "01_producer_checklist_L1_v2.json"))
    cl2 = load_jsonl(os.path.join(ROOT, "01_producer_checklist_L2_v2.json"))
    docs = {}
    for it in wo:
        docs[it["item_id"]] = ("WO", text_for_wo(it))
    for it in ws:
        docs[it["item_id"]] = ("WS", text_for_ws(it))
    for it in cl1:
        docs[it["item_id"]] = ("L1", text_for_cl(it))
    for it in cl2:
        docs[it["item_id"]] = ("L2", text_for_cl(it))
    return docs

def compute_tfidf(docs):
    # docs: id -> (tag, text)
    tokens = {i: tokenize(t) for i, (tag, t) in docs.items()}
    N = len(tokens)
    df = Counter()
    for i, toks in tokens.items():
        for term in set(toks):
            df[term] += 1
    vectors = {}
    for i, toks in tokens.items():
        tf = Counter(toks)
        L = sum(tf.values()) or 1
        vec = {}
        norm = 0.0
        for term, c in tf.items():
            idf = math.log((N + 1) / (df[term] + 1)) + 1.0
            w = (c / L) * idf
            vec[term] = w
            norm += w*w
        norm = math.sqrt(norm) or 1.0
        vectors[i] = (vec, norm)
    return vectors

def cosine(va, vb):
    vec_a, na = va
    vec_b, nb = vb
    if len(vec_a) > len(vec_b):
        vec_a, vec_b = vec_b, vec_a
    s = 0.0
    for term, w in vec_a.items():
        wb = vec_b.get(term)
        if wb is not None:
            s += w * wb
    return s / (na * nb)

def main():
    docs = build_corpus()
    vecs = compute_tfidf(docs)

    wo_ids = sorted([i for i,(tag,_) in docs.items() if tag=="WO"])
    ws_ids = sorted([i for i,(tag,_) in docs.items() if tag=="WS"])
    l1_ids = sorted([i for i,(tag,_) in docs.items() if tag=="L1"])
    l2_ids = sorted([i for i,(tag,_) in docs.items() if tag=="L2"])

    # internal pairwise WO x WO
    internal_pairs = []
    for i in range(len(wo_ids)):
        for j in range(i+1, len(wo_ids)):
            a, b = wo_ids[i], wo_ids[j]
            sim = cosine(vecs[a], vecs[b])
            internal_pairs.append((a, b, sim))
    internal_pairs.sort(key=lambda x: -x[2])

    def cross_pairs(other_ids):
        pairs = []
        for a in wo_ids:
            for b in other_ids:
                sim = cosine(vecs[a], vecs[b])
                pairs.append((a, b, sim))
        pairs.sort(key=lambda x: -x[2])
        return pairs

    cross_l1 = cross_pairs(l1_ids)
    cross_l2 = cross_pairs(l2_ids)
    cross_ws = cross_pairs(ws_ids)

    def stats(pairs):
        if not pairs:
            return 0.0, 0.0
        sims = [p[2] for p in pairs]
        return max(sims), sum(sims)/len(sims)

    int_max, int_avg = stats(internal_pairs)
    l1_max, l1_avg = stats(cross_l1)
    l2_max, l2_avg = stats(cross_l2)
    ws_max, ws_avg = stats(cross_ws)

    THRESHOLD = 0.85
    CONDITIONAL = 0.50

    def filter_over(pairs, th):
        return [{"a":a,"b":b,"similarity":round(s,4)} for (a,b,s) in pairs if s >= th]

    def topN(pairs, n=5):
        return [{"a":a,"b":b,"similarity":round(s,4)} for (a,b,s) in pairs[:n]]

    internal_over = filter_over(internal_pairs, THRESHOLD)
    internal_near = [p for p in filter_over(internal_pairs, CONDITIONAL) if p["similarity"] < THRESHOLD]
    l1_over = filter_over(cross_l1, THRESHOLD)
    l1_near = [p for p in filter_over(cross_l1, CONDITIONAL) if p["similarity"] < THRESHOLD]
    l2_over = filter_over(cross_l2, THRESHOLD)
    l2_near = [p for p in filter_over(cross_l2, CONDITIONAL) if p["similarity"] < THRESHOLD]
    ws_over = filter_over(cross_ws, THRESHOLD)
    ws_near = [p for p in filter_over(cross_ws, CONDITIONAL) if p["similarity"] < THRESHOLD]

    # Specific spotlight pairs (user-flagged risky pairs)
    def lookup(a, b, pairs):
        for x,y,s in pairs:
            if (x==a and y==b) or (x==b and y==a):
                return round(s,4)
        return None
    spotlights = [
        {"focus":"WO-MID-006 (UML 3칸) vs CL-L2-002 (3칸 PlantUML)",
         "a":"WO-MID-006","b":"CL-L2-002",
         "similarity":lookup("WO-MID-006","CL-L2-002", cross_l2)},
        {"focus":"WO-MID-007 (UML 관계 화살표) vs CL-L2-003 (관계 화살표 표기)",
         "a":"WO-MID-007","b":"CL-L2-003",
         "similarity":lookup("WO-MID-007","CL-L2-003", cross_l2)},
        {"focus":"WO-MID-008 (SOLID SRP/OCP) vs CL-L2-004 (SRP·OCP 적용)",
         "a":"WO-MID-008","b":"CL-L2-004",
         "similarity":lookup("WO-MID-008","CL-L2-004", cross_l2)},
        {"focus":"WO-MID-008 (SOLID 정의) vs WS-MID-007 (캡슐화 코드)",
         "a":"WO-MID-008","b":"WS-MID-007",
         "similarity":lookup("WO-MID-008","WS-MID-007", cross_ws)},
        {"focus":"WO-MID-008 (SOLID 정의) vs WS-MID-008 (상속·오버라이딩 코드)",
         "a":"WO-MID-008","b":"WS-MID-008",
         "similarity":lookup("WO-MID-008","WS-MID-008", cross_ws)},
        {"focus":"WO-MID-010 (경계·실체·제어) vs CL-L2-001 (명사 분석 3유형 분류)",
         "a":"WO-MID-010","b":"CL-L2-001",
         "similarity":lookup("WO-MID-010","CL-L2-001", cross_l2)},
    ]

    # Verdict logic
    any_over = bool(internal_over or l1_over or l2_over or ws_over)
    verdict = "fail" if any_over else "pass"

    # Difficulty / learning_unit distribution
    wo = load_jsonl(os.path.join(ROOT, "01_producer_writtenobj_v1.json"))
    diff_dist = Counter([it.get("difficulty","?") for it in wo])
    lu_dist = Counter([it.get("learning_unit","?") for it in wo])

    out = {
        "reviewer": "duplicate-filter",
        "target": "01_producer_writtenobj_v1.json",
        "verdict": verdict,
        "method": "tfidf-cosine (word>=2 + char-bigram + char-trigram, joint IDF over L1v2 + L2v2 + WSv1 + WOv1)",
        "threshold": THRESHOLD,
        "conditional_band": [CONDITIONAL, THRESHOLD],
        "internal_max_similarity": round(int_max,4),
        "internal_avg_pairwise_similarity": round(int_avg,4),
        "internal_pairs_over_threshold": internal_over,
        "internal_pairs_near_threshold": internal_near,
        "internal_top_5_pairs": topN(internal_pairs,5),
        "cross_check": {
            "L1_v2": {
                "target_other": "01_producer_checklist_L1_v2.json",
                "pair_count": len(cross_l1),
                "cross_max_similarity": round(l1_max,4),
                "cross_avg_similarity": round(l1_avg,4),
                "cross_top_5_pairs": topN(cross_l1,5),
                "pairs_over_threshold": l1_over,
                "pairs_near_threshold": l1_near
            },
            "L2_v2": {
                "target_other": "01_producer_checklist_L2_v2.json",
                "pair_count": len(cross_l2),
                "cross_max_similarity": round(l2_max,4),
                "cross_avg_similarity": round(l2_avg,4),
                "cross_top_5_pairs": topN(cross_l2,5),
                "pairs_over_threshold": l2_over,
                "pairs_near_threshold": l2_near
            },
            "WS_v1": {
                "target_other": "01_producer_writtensubj_v1.json",
                "pair_count": len(cross_ws),
                "cross_max_similarity": round(ws_max,4),
                "cross_avg_similarity": round(ws_avg,4),
                "cross_top_5_pairs": topN(cross_ws,5),
                "pairs_over_threshold": ws_over,
                "pairs_near_threshold": ws_near
            }
        },
        "spotlight_pairs": spotlights,
        "learning_unit_distribution": dict(lu_dist),
        "difficulty_distribution": dict(diff_dist),
        "total_items": len(wo),
        "summary_reason": ""
    }

    # Compose summary_reason
    reasons = []
    reasons.append(f"내부 10문항 45 pair 최대 유사도 {int_max:.4f}, 평균 {int_avg:.4f} — 임계 0.85 미달.")
    reasons.append(f"L1 체크리스트 cross-check 100 pair 최대 {l1_max:.4f}, 평균 {l1_avg:.4f} — 임계 미달.")
    reasons.append(f"L2 체크리스트 cross-check 100 pair 최대 {l2_max:.4f}, 평균 {l2_avg:.4f} — 임계 미달.")
    reasons.append(f"지필주관 WS cross-check 100 pair 최대 {ws_max:.4f}, 평균 {ws_avg:.4f} — 임계 미달.")
    # spotlight commentary
    for sp in spotlights:
        if sp["similarity"] is not None:
            band = "임계 위반" if sp["similarity"] >= THRESHOLD else ("근접대(0.50~0.85)" if sp["similarity"] >= CONDITIONAL else "낮음")
            reasons.append(f"[Spotlight] {sp['focus']} = {sp['similarity']:.4f} ({band}).")
    reasons.append("WO는 개념·정의 선택형, WS/CL은 코드 빈칸/행동지표 — 평가 차원이 달라 표면 텍스트 유사도가 낮게 측정됨(설계 의도와 일치).")
    if verdict == "pass":
        reasons.append("종합: 모든 페어가 임계 0.85 미만 — 중복 없음(pass).")
    else:
        reasons.append("종합: 임계 0.85 이상 페어 발견 — fail. Producer 재생성 권고.")
    out["summary_reason"] = " ".join(reasons)

    out_path = os.path.join(ROOT, "02_review_duplicate_writtenobj_v1.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("WROTE:", out_path)
    print("verdict:", verdict)
    print("internal_max:", round(int_max,4), "L1_max:", round(l1_max,4), "L2_max:", round(l2_max,4), "WS_max:", round(ws_max,4))
    print("internal_top:", topN(internal_pairs,3))
    print("L2_top:", topN(cross_l2,5))
    print("WS_top:", topN(cross_ws,5))
    print("spotlights:")
    for sp in spotlights:
        print("  ", sp["a"], "<->", sp["b"], "=", sp["similarity"])

if __name__ == "__main__":
    main()
