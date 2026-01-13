from core.loader import build_llm
import os
def tool_direct_llm(query):
    llm = build_llm()
    result = llm.invoke(query)
    answer = result.content if hasattr(result, "content") else result
    return {"answer": answer, "mode": "direct"}


def tool_rag(query, vectordb):
    docs = vectordb.similarity_search(query, k=2)

    if not docs:
        return {"answer": "Not found in document.", "mode": "rag", "source": []}

    merged = []
    sources = []

    for d in docs:
        merged.append(d.page_content[:400])

        file = os.path.basename(d.metadata.get("source", "unknown"))
        page = d.metadata.get("page", None)

        sources.append({"file": file, "page": page})

    answer = "\n".join(merged)

    return {
        "answer": answer,
        "mode": "rag",
        "source": sources
    }


def agent_decision(query, vectordb, threshold=0.25):
    if not vectordb:
        return "direct"

    docs_scores = vectordb.similarity_search_with_score(query, k=1)
    if not docs_scores:
        return "direct"

    doc, score = docs_scores[0]

    # Check overlap between query tokens & document tokens → cheap semantic signal
    overlap = sum(1 for w in query.lower().split() if w in doc.page_content.lower())

    if overlap >= 2:
        return "rag"

    return "rag" if score <= threshold else "direct"

