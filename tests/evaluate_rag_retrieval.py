'''Evaluate whether top-k OWASP retrieval returns topic-relevant passages.

Requires the dependencies in requirements.txt and a downloaded
all-MiniLM-L6-v2 Sentence Transformers model. No Groq API key is required.
'''
from __future__ import annotations

import faiss
from sentence_transformers import SentenceTransformer

from rag.rag_pipeline import load_documents, split_into_chunks


QUERIES = {
    "SQL injection": (
        "How should SQL queries handle untrusted input?",
        ("parameterized", "prepared", "query"),
    ),
    "Cross-site scripting": (
        "How should applications prevent cross-site scripting in rendered HTML?",
        ("escape", "sanitize", "untrusted"),
    ),
    "Hardcoded secrets": (
        "How should API keys and passwords be stored?",
        ("secret", "environment", "credential"),
    ),
}


def main() -> int:
    documents = load_documents()
    chunks = []
    for document in documents:
        chunks.extend(split_into_chunks(document["text"]))
    if not chunks:
        raise RuntimeError("No OWASP knowledge-base chunks were loaded.")

    model = SentenceTransformer("all-MiniLM-L6-v2")
    vectors = model.encode(chunks, convert_to_numpy=True).astype("float32")
    faiss.normalize_L2(vectors)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    passed = 0
    for topic, (query, expected_terms) in QUERIES.items():
        query_vector = model.encode([query], convert_to_numpy=True).astype("float32")
        faiss.normalize_L2(query_vector)
        _, indices = index.search(query_vector, min(3, len(chunks)))
        retrieved = "\n".join(
            chunks[int(i)] for i in indices[0] if int(i) >= 0
        ).lower()
        relevant = any(term in retrieved for term in expected_terms)
        passed += int(relevant)
        print(f"{topic}: {'PASS' if relevant else 'REVIEW'}")
        if not relevant:
            print("  Top retrieved passages did not contain the expected topic terms.")

    print(f"Retrieval relevance checks: {passed}/{len(QUERIES)}")
    return 0 if passed == len(QUERIES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
