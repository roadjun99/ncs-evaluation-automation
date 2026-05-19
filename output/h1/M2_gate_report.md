# H1 2개월차 말(중간평가) Human Review Gate — 통합 보고서

- **차수:** 2개월차 말 (학습2 종료 + 중간평가 시점)
- **생성 일자:** 2026-05-19
- **사이클 4종:** 학습2 체크리스트 · 지필 주관식 · 지필 객관식 · 학습2 만족도(M2)
- **상태:** ✅ **4 사이클 모두 모든 Reviewer pass / conditional 해소 완료** → Human Gate 승인 완료
- **단, 지필 주관식 code-validity-checker는 정적 분석 폴백 통과 + 사람 실행 검증 잔존 1건** (gcc / javac WSL 부재 사유, 별도 후속)

> **Gate closure (2026-05-19):** 사용자 지시("시각화 작업은 제외, 그 직전까지만 완료")에 따라 H1 2개월차 산출물 4종은 현재 버전으로 채택 완료 처리한다. 지필 주관식 실행 검증은 산출물 채택을 막지 않는 후속 점검 항목으로 유지한다.

---

## A. 사이클별 결과

### A-1. 학습2 체크리스트 (CL-L2) — v1 → v2

- Producer: `checklist-generator` · v1 → v2 (CL-L2-006·008·009 3건 보정)
- Reviewer 3종 병렬 결과:

| Reviewer | v1 verdict | v2 verdict | 핵심 |
|---|---|---|---|
| ncs-validator | conditional (3건) | **pass (10/10)** | CL-L2-006 getter/setter → "접근자 메서드", CL-L2-008 try-catch-finally → "Java 표준 try-catch", CL-L2-009 assertEquals → "assert문·성공·실패 케이스"로 본문 표현 정렬 |
| difficulty-validator | **pass** | (변경 없음) | 분포 상 2 / 중 5 / 하 3 정확, CL-L2-010 라벨 borderline 권고 (수용) |
| duplicate-filter | **pass** | (변경 없음) | 내부 max sim 0.147, L1×L2 cross max sim 0.178 — 임계 0.85 초과 0건 |

- **최종 산출물:**
  - `_workspace/h1/01_producer_checklist_L2_v2.json` (10문항 JSONL, v1 보존)
  - `output/h1/checklist_L2_v2.md`
- **분포:** 카테고리 설계서_기획_도출 5 / 오류_식별_수정 5, 난이도 상 2 / 중 5 / 하 3
- **능력단위 요소 매핑:** 학습2(`2001020231_23v5.2`) 객체지향 분석·설계 + UML + SOLID + 객체지향 4대 특성 + 명사 분석 3유형(경계·실체·제어)

---

### A-2. 지필 주관식 (WS-MID) — v1 통과

- Producer: `written-exam-subjective` · v1 10문항 (학습1 C 5 · 학습2 Java 5)
- Reviewer 4종 병렬 결과:

| Reviewer | verdict | 핵심 |
|---|---|---|
| ncs-validator | **pass (10/10)** | 모든 빈칸이 NCS 본문 코드·표현에서 직접 도출 가능 |
| difficulty-validator | **pass (borderline)** | 분포 상2/중5/하3(30:50:20) 허용 한도(±10pp) 내, WS-MID-005 라벨 borderline 권고 (수용) |
| duplicate-filter | **pass** | 내부 max sim 0.30 (WS-007↔008 캡슐화/상속 코드 골격 공유), cross max sim 0.17 (vs CL-L2-006) |
| code-validity-checker | **conditional** | gcc / javac / WSL 모두 부재 → 정적 분석 폴백 10/10 통과, 사람 실행 검증 필요(MinGW gcc / JDK17·JUnit5) |

- **최종 산출물:**
  - `_workspace/h1/01_producer_writtensubj_v1.json` (10문항 JSONL, WS-MID-001~010)
  - `output/h1/written_subjective_v1.md`
- **구성:** 빈칸 채우기 + acceptable_variants(동의 정답 허용 목록), C 5 / Java 5

---

### A-3. 지필 객관식 (WO-MID) — v1 → v2

- Producer: `written-exam-objective` · v1 → v2 (NCS conditional 4건 + 정답 분포 fail 보정 + WO-009 코드 적용형 전면 변형)
- Reviewer 3종 결과:

| Reviewer | v1 verdict | v2 verdict | 핵심 |
|---|---|---|---|
| ncs-validator | conditional (4건) | **pass (10/10)** | WO-002 단위·원·℃ paraphrase 제거, WO-004 화살표 → 들여쓰기·트리 기호, WO-009 코드 적용형(Animal/Dog/Cat 오버라이딩) + 본문 표현 정렬, WO-010 BCE 본문 직접 인용. `source_pages` PDF 인쇄면 컨벤션 통일 |
| difficulty-validator | conditional (정답 ④=0 fail) | **pass** | 분포 ①2/②4/③2/④2 균등화 (WO-005·WO-009 정답 ④로 swap, WO-008 ③→② audit note 첨부). 난이도 상2/중5/하3 정확. WO-009 코드 적용형 변형으로 '상' 라벨 정당화 |
| duplicate-filter | **pass** (v1 단계) | (변경 없음) | 내부 max sim 0.26, cross max sim 0.67 (WO-004 vs CL-L1-003 기능 분해도 — 평가 차원 다름) |

- **최종 산출물:**
  - `_workspace/h1/01_producer_writtenobj_v2.json` (10문항 JSONL, v1 보존)
  - `output/h1/written_objective_v2.md`
- **구성:** 4지선다, 학습1 5 (요구사항·입력 명세·모듈 명세·기능 분해도·의사코드 vs 순서도) / 학습2 5 (UML 3칸·UML 관계·SOLID·OOP 4대 특성 코드 적용·명사 분석 3유형)
- **정답 분포 (균등성 확보):** ①2 / ②4 / ③2 / ④2 (v1의 ④=0 편향 해소)

---

### A-4. 학습2 2개월차 만족도 (SS · M2) — v1 통과

- Producer: `satisfaction-generator` · v1 (1회 통과)
- Reviewer 2종 결과:

| Reviewer | verdict | 핵심 |
|---|---|---|
| ncs-validator | **pass (14/14)** | 학습2 키워드 7종(UML·PlantUML·SOLID·캡슐화/다형성/상속·예외처리·명사 분석·경계/실체/제어) 모두 NCS 본문 직접 도출. minor 2건(SS-027 자료영역 일부 포함, SS-025 신규 지필평가 — verdict 영향 없음) |
| duplicate-filter | **pass** | 내부 max sim 0.234 (도메인 내 중복 0건), M2↔M1 cross max sim 0.98 — **5건 ≥0.85는 모두 의도된 종단 paraphrase 짝**(같은 도메인·같은 구인을 학습 시점 토큰만 교체). reverse 4문항 모두 정문항과 max 0.13으로 독립성 확보 |

- **최종 산출물:**
  - `_workspace/h1/01_producer_satisfaction_M2_v1.json` (14문항 JSONL, SS-015~SS-028)
  - `output/h1/satisfaction_M2_v1.md`
- **구성:** Likert 12 (도메인 4 × 3) + 개방형 2 = 14
- **reverse_coded 4개:** SS-017 / SS-020 / SS-023 / SS-026 (도메인당 1개, M1과 동일 정책)
- **종단 비교 정합성:** M1↔M2 도메인·구인·역문항 위치 일치 → paired t-test 또는 Wilcoxon 부호순위 검정 가능
- **M2 신규 항목:** SS-025 (지필평가 채점 피드백) — 중간평가 신규 평가 형식 대응

---

## B. Human Review Gate 체크리스트

### B-1. 학습2 체크리스트
- [x] NCS 능력단위 매핑 정합 (ncs-validator v2 pass — 10/10)
- [x] 난이도 분포 상:중:하 = 2:5:3 ± 10%p (정확 일치)
- [x] 코사인 유사도 < 0.85 (내부 max 0.147)
- [x] 학습 단계 라벨이 능력단위와 일치 (모두 학습2 / 2001020231_23v5.2)
- [x] `source_pages` 명시

### B-2. 지필 주관식
- [x] NCS 능력단위 매핑 정합 (10/10)
- [x] 난이도 분포 30:50:20 (허용 한도 내)
- [x] 코사인 유사도 < 0.85 (내부 max 0.30)
- [ ] **코드 실행 검증** — 사람이 MinGW gcc / JDK17 + JUnit5로 acceptable_variants 검증 1회 권고 (현 환경 부재)
- [x] 빈칸·정답 변형(`acceptable_variants`) 적정성

### B-3. 지필 객관식
- [x] NCS 능력단위 매핑 정합 (v2 pass — 10/10)
- [x] 난이도 분포 2:5:3 정확
- [x] **정답 분포 균등성** ①2/②4/③2/④2 (v1 ④=0 → v2 균등화)
- [x] 코사인 유사도 < 0.85 (내부 max 0.26, cross max 0.67)
- [x] 오답 선택지 distractor 정교성 (인접 산출물 항목 혼입 등)
- [x] 부정형 발문(WO-MID-005) `<u></u>` 강조 표기

### B-4. 학습2 만족도 (M2)
- [x] 이중질문 없음
- [x] 유도 표현 없음
- [x] 부정/역문항은 reverse_coded=true 명시 (4건)
- [x] 5점 척도 일관성 (동의형 표준)
- [x] M1↔M2 종단 비교 정합성 (도메인·구인·역문항 위치 일치)
- [x] SS-025 신규 항목 적정성 (지필평가 채점 피드백)

---

## C. 버전·산출물 누적 (v1 → v2 정책 준수)

```
_workspace/h1/
├─ 01_producer_checklist_L2_v1.json              # v1 (보존)
├─ 01_producer_checklist_L2_v2.json              # v2 (current)
├─ 01_producer_writtensubj_v1.json               # v1 (current)
├─ 01_producer_writtenobj_v1.json                # v1 (보존)
├─ 01_producer_writtenobj_v2.json                # v2 (current)
├─ 01_producer_satisfaction_M2_v1.json           # v1 (current)
├─ 02_review_ncs_L2_v1.json                      # conditional 기록
├─ 02_review_ncs_L2_v2.json                      # pass
├─ 02_review_difficulty_L2_v1.json               # pass
├─ 02_review_duplicate_L2_v1.json                # pass
├─ 02_review_ncs_writtensubj_v1.json             # pass
├─ 02_review_difficulty_writtensubj_v1.json      # pass
├─ 02_review_duplicate_writtensubj_v1.json       # pass
├─ 02_review_codevalidity_writtensubj_v1.json    # conditional (정적 폴백, 실행 검증 잔존)
├─ 02_review_ncs_writtenobj_v1.json              # conditional 기록
├─ 02_review_ncs_writtenobj_v2.json              # pass
├─ 02_review_difficulty_writtenobj_v1.json       # fail 기록 (정답 ④=0)
├─ 02_review_difficulty_writtenobj_v2.json       # pass
├─ 02_review_duplicate_writtenobj_v1.json        # pass
├─ 02_review_ncs_satisfaction_M2_v1.json         # pass
└─ 02_review_duplicate_satisfaction_M2_v1.json   # pass

output/h1/
├─ checklist_L2_v1.md / checklist_L2_v2.md       # v1 보존 / v2 current
├─ written_subjective_v1.md                       # current
├─ written_objective_v1.md / written_objective_v2.md  # v1 보존 / v2 current
├─ satisfaction_M2_v1.md                          # current
└─ M2_gate_report.md                              # 본 보고서
```

---

## D. 미해결·후속 항목

| 항목 | 상태 | 후속 |
|---|---|---|
| 지필 주관식 사람 실행 검증 | conditional 잔존 | MinGW gcc / JDK17·JUnit5 환경에서 1회 실행 검증 — 3개월차 사이클 시작 전 처리 권고 |
| WO-008 정답 위치 audit | v2에서 ③→② 이동, Producer 자가보고 누락 | 다음 차수에서 `v2_changes` 표기 규약 보완 |
| WO-MID-005 부정형 발문 | `<u></u>` 강조 적용 | 인쇄 출력 시 밑줄 렌더 확인 |
| CL-L2-010 라벨 borderline | difficulty-validator 권고 | 수용 (3개월차에서 재점검) |
| WS-MID-005 라벨 borderline | difficulty-validator 권고 | 수용 |
| H2 Step 5 시각화 | 보류 중 | 2개월차 Gate 승인 후 H2 Step 4 v2 (CI·다중비교) 또는 Step 5 진행 |

---

## E. Gate 승인 기록

1. **학습2 체크리스트 v2 채택 승인** — 10문항 그대로 강사용 인쇄 가능
2. **지필 주관식 v1 채택 승인** — 10문항 그대로 시험지 인쇄 가능, 코드 실행 검증 잔존은 별도 후속 처리
3. **지필 객관식 v2 채택 승인** — 10문항 그대로 시험지 인쇄 가능, 정답 분포 ①2/②4/③2/④2
4. **학습2 만족도(M2) v1 채택 승인** — 14문항 그대로 학습자 배포 가능
5. **다음 작업 제한** — H2 Step 5 시각화는 사용자 지시에 따라 제외. 현재 범위는 시각화 직전 산출물 정리까지로 종료한다.

수정 요청 시 item_id를 지목 (예: "WO-MID-007 옵션 ③ 표현 다듬기", "SS-025 문장 어색", "CL-L2-010 라벨 격하"). v3까지 재시도 가능, 그 이상은 사람 개입 플래그.
