# H1 1개월차 말 Human Review Gate — 통합 보고서

- **차수:** 1개월차 말 (학습1 종료 시점)
- **생성 일자:** 2026-05-18
- **사이클:** 학습1 체크리스트 + 학습1 1개월차 만족도
- **상태:** ✅ **두 사이클 모두 모든 Reviewer pass** → Human Gate 승인 대기

---

## A. 사이클별 결과

### A-1. 학습1 체크리스트 (CL-L1)

- Producer: `checklist-generator` · v1 → v2 (CL-L1-005 1건 보정)
- Reviewer 3종 병렬 결과:

| Reviewer | v1 verdict | v2 verdict | 핵심 |
|---|---|---|---|
| ncs-validator | conditional (9/10) | **pass (10/10)** | CL-L1-005 행동지표 "순서도 4종 기호" → "의사 코드 또는 순서도로 도식화", source_pages [22,34]→[22] |
| difficulty-validator | pass | (변경 없음) | 분포 상 2 / 중 5 / 하 3 정확, CL-L1-010 minor (수용) |
| duplicate-filter | pass | (변경 없음) | max sim 0.195 (CL-L1-001↔002), 임계 0.85 초과 0건 |

- **최종 산출물:**
  - `_workspace/h1/01_producer_checklist_L1_v2.json` (10문항 JSONL, v1 보존)
  - `output/h1/checklist_L1_v2.md` (강사 가독 표)
- **분포:** 카테고리 설계서_기획_도출 5 / 오류_식별_수정 5, 난이도 상 2 / 중 5 / 하 3
- **능력단위 요소 매핑:** 1.1(요구사항) × 3 / 1.2(입출력) × 3 / 1.3(도식화) × 4

### A-2. 학습1 1개월차 만족도 (SS · M1)

- Producer: `satisfaction-generator` · v1 (1회 통과)
- Reviewer 2종 병렬 결과:

| Reviewer | verdict | 핵심 |
|---|---|---|
| ncs-validator | **pass** (14/14, 위반 0건, minor 1건 — SS-013 도메인 경계) | NCS 모듈 컨텍스트·학습1 시점 적합, cross-harness drift 없음 (6/6 보존) |
| duplicate-filter | **pass** | max sim 0.32 (SS-013↔014 개방형 안내문), reverse 4문항 모두 정문항과 max sim ≤ 0.158 |

- **최종 산출물:**
  - `_workspace/h1/01_producer_satisfaction_M1_v1.json` (14문항 JSONL)
  - `output/h1/satisfaction_M1_v1.md` (학습자 배포용 표)
- **구성:** Likert 12 (도메인 4 × 3) + 개방형 2 = 14
- **reverse_coded 4개:** SS-003, SS-006, SS-009, SS-012 (도메인당 1개)
- **Cross-harness:** H2 v1.1과 6/12 재사용 (SAT-2.1/2.2/3.1/4.1/4.2/5.1 ↔ SS-001/002/004/007/008/010)

---

## B. Human Review Gate 체크리스트

### B-1. H1 평가문항 사이클 공통 (pipeline-orchestrator)

#### 학습1 체크리스트
- [ ] NCS 능력단위 매핑 정합 (ncs-validator v2 pass — 10/10)
- [ ] 난이도 분포 상:중:하 = 2:5:3 ± 10%p (정확 일치)
- [ ] 코사인 유사도 < 0.85 (max 0.195)
- [ ] 학습 단계 라벨이 능력단위와 일치 (모두 학습1 / 2001020231_23v5.1)
- [ ] `source_pages`(NCS 출처) 명시 (모두 20~50 범위)

#### 학습1 만족도
- [ ] 이중질문 없음 (ncs-validator·duplicate-filter 교차 확인)
- [ ] 유도 표현 없음
- [ ] 부정/역문항은 reverse_coded=true 명시 (4건)
- [ ] 5점 척도 일관성 (동의형 표준)
- [ ] 학습자가 모를 정보 요구 없음

---

## C. 버전·산출물 누적 (v1 → v2 정책 준수)

```
_workspace/h1/
├─ 01_producer_checklist_L1_v1.json        # v1 (보존)
├─ 01_producer_checklist_L1_v2.json        # v2 (current)
├─ 01_producer_satisfaction_M1_v1.json     # v1 (current)
├─ 02_review_ncs_L1_v1.json                # v1 conditional 기록
├─ 02_review_ncs_L1_v2.json                # v2 pass
├─ 02_review_difficulty_L1_v1.json         # pass (v2 영향 없음)
├─ 02_review_duplicate_L1_v1.json          # pass (v2 영향 없음)
├─ 02_review_ncs_satisfaction_M1_v1.json   # pass
└─ 02_review_duplicate_satisfaction_M1_v1.json  # pass

output/h1/
├─ checklist_L1_v1.md          # v1 (보존)
├─ checklist_L1_v2.md          # v2 (사람 검토용)
├─ satisfaction_M1_v1.md       # v1 (배포용)
└─ M1_gate_report.md           # 본 보고서
```

---

## D. 사용자에게 묻는 질문 (Gate)

1. **학습1 체크리스트 v2 채택 승인?** (10문항 그대로 강사용으로 인쇄)
2. **학습1 만족도 v1 채택 승인?** (14문항 그대로 학습자에게 배포)
3. **다음 사이클 진입:** 2개월차 말 (학습2 체크리스트 + 지필주관 + 지필객관 + 학습2 만족도 — 4 cycle), 또는 H2 Step 3 전처리 우선 처리.

수정 요청 시 item_id를 지목해 주세요 (예: "CL-L1-007의 하 기준을 더 완화", "SS-005 문장 다듬기"). v3까지 재시도 가능, 그 이상은 사람 개입 플래그.
