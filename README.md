           ┌──────────────────────────────┐
           │        User / Frontend       │
           └───────────────┬──────────────┘
                           │ HTTP (POST)
                           ▼
                 ┌────────────────────────┐
                 │      /ask (API)        │
                 └──────────┬─────────────┘
                            │
                     Agent Decision Logic
                            │
            ┌───────────────┴────────────────┬──────────────┐
            │                                │              │
    Direct LLM Mode                     RAG Mode     (Future Tools)
            │                                │
   Azure OpenAI Completion           FAISS Vector Search
                                           │
                                   Retrieve Top-k Chunks
                                           │
                                   Minimal Merge / Cheap
                                           │
                           ┌──────────────────────────────┐
                           │     Final Answer + Source     │
                           └──────────────────────────────┘

Environment: Azure App Service / Functions
Compute: CPU Only (Cheap)
Storage: FS + Local FAISS
LLM: Azure OpenAI GPT-4o



| Feature              | Status                                  |
| -------------------- | --------------------------------------- |
| Core AI Agent        | ✔ Implemented                           |
| RAG                  | ✔ FAISS implemented                     |
| Agent Decision Logic | ✔ Similarity Threshold                  |
| Direct LLM Mode      | ✔ Enabled                               |
| Document Upload      | ✔ PDF / DOCX / TXT                      |
| Azure OpenAI         | ✔ Used                                  |
| Sample Docs          | ✔ Preloaded                             |
| Endpoint `/ask`      | ✔ Unified                               |
| Structured Output    | ✔ `query`, `answer`, `mode`, `source`   |
| Logging              | ✔ Basic                                 |
| Memory               | ✔ Light session memory                  |
| Token Optimization   | ✔ No chain-of-thought, no LLM for chunk |
| Deployment           | ✔ Azure-ready                           |
| Cost Model           | ✔ Low Cost                              |
| Bonus Tooling        | ✔ CORS + validation                     |


🧰 Tech Stack
Backend

FastAPI

Python 3.11 / 3.12

LLM & RAG

Azure OpenAI (GPT-4o)

LangChain

FAISS (local / no cloud billing)

Recursive text splitting

Document Formats

✔ PDF
✔ DOCX
✔ TXT

Agentic Components

Decision Rule: Similarity threshold + query semantics

Tools: direct_llm, rag

Memory: Session-based list

Cost Optimization:

💸 No embedding during live queries
💸 No chain-of-thought LLM explanation in RAG path
💸 No chunk re-ranking models
💸 FAISS local = 0$ storage
💸 Session-only memory (RAM)