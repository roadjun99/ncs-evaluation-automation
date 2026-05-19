---
name: rag-retrieval
description: NCS 모듈 청크 JSON을 ko-sbert로 임베딩하여 ChromaDB(컬렉션명 ncs_programming_module)에 적재하고, 학습 단계·평가 유형·키워드로 top_k=5 검색을 제공한다. 평가 문항을 생성하거나 NCS 매핑을 검증할 때 호출. ChromaDB가 없으면 키워드+페이지 범위 폴백.
---

# rag-retrieval

## 인덱싱 (1회성)

### 임베딩 모델
- 기본: `jhgan/ko-sbert-sts` (한국어 SBERT, 768차원)
- 대안: `BAAI/bge-m3` (다국어, 1024차원)

### ChromaDB 컬렉션
- 컬렉션명: `ncs_programming_module`
- 메타데이터 필드: `chunk_id, section, learning_unit, pages, tokens, code_language`

```python
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("jhgan/ko-sbert-sts")
client = chromadb.PersistentClient(path="_workspace/ncs/chroma")
collection = client.get_or_create_collection(
    name="ncs_programming_module",
    metadata={"hnsw:space": "cosine"}
)

def index_chunks(chunks: list[dict]):
    embeddings = model.encode([c["text"] for c in chunks], normalize_embeddings=True).tolist()
    collection.add(
        ids=[c["chunk_id"] for c in chunks],
        embeddings=embeddings,
        documents=[c["text"] for c in chunks],
        metadatas=[{k: v for k, v in c.items() if k not in ("text", "chunk_id")} for c in chunks]
    )
```

## 검색

### 표준 호출
```python
def retrieve(query: str, learning_unit: str | None = None,
             section: str | None = None, top_k: int = 5) -> list[dict]:
    where = {}
    if learning_unit: where["learning_unit"] = learning_unit
    if section: where["section"] = section
    q_emb = model.encode([query], normalize_embeddings=True).tolist()
    res = collection.query(
        query_embeddings=q_emb,
        n_results=top_k,
        where=where or None
    )
    return [
        {"chunk_id": cid, "text": doc, "meta": meta, "distance": dist}
        for cid, doc, meta, dist in zip(
            res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]
        )
    ]
```

### top_k 정책
- 기본 5
- 코드 예제 필요 시 (section="example_code") → top_k=3
- NCS 매핑 검증용 → top_k=8 (recall 우선)

## 폴백: 키워드 + 페이지 범위
ChromaDB 부재 또는 임베딩 모델 로딩 실패 시:

```python
def fallback_retrieve(chunks: list[dict], query: str,
                      learning_unit: str | None = None, top_k: int = 5):
    keywords = [t for t in query.split() if len(t) > 1]
    scored = []
    for c in chunks:
        if learning_unit and c["learning_unit"] != learning_unit:
            continue
        score = sum(c["text"].count(k) for k in keywords)
        if score: scored.append((score, c))
    scored.sort(key=lambda x: -x[0])
    return [c for _, c in scored[:top_k]]
```

학습 단계별 페이지 범위(폴백 시 우선 필터):
- 학습1: 20~50
- 학습2: 51~85
- 학습3: 86~110

## 호출 측 사용 패턴
Producer 에이전트(checklist-generator, written-exam-* 등)는 작업 시작 시 반드시:
1. `learning_unit` + 평가 유형 키워드로 retrieve 호출
2. 반환 청크 5개를 시스템 프롬프트의 `<context>` 블록에 첨부
3. 출처 메타데이터(pages, chunk_id)를 출력 JSON `source_pages`에 포함
