from fastapi import UploadFile, File
from rag.vectordb import preload_sample_documents, load_vectordb, add_document_to_vectordb
from core.agent import agent_decision, tool_direct_llm, tool_rag
from pydantic import BaseModel
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from contextlib import asynccontextmanager
from log import log
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("ai-agent")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    query: str
    session_id: Optional[str] = "default"


@asynccontextmanager
async def lifespan(app: FastAPI):
    preload_sample_documents()
    log.info("[PRELOAD] sample documents loaded into FAISS")
    yield


app = FastAPI(lifespan=lifespan)


@app.post("/ask")
async def ask(req: AskRequest):
    log.info(f"[ASK] query='{req.query}' session='{req.session_id}'")
    vectordb = load_vectordb()
    
    mode = agent_decision(req.query, vectordb)
    log.info(f"[AGENT] decision mode='{mode}'")
    

    # Default (Direct LLM)
    if mode == "direct":
        result = tool_direct_llm(req.query)
        log.info(f"[LLM] direct response returned")
        return {
            "query": req.query,
            "answer": result["answer"],
            "mode": "direct",
            "source": []
        }

    # RAG path (with source trace)
    docs = vectordb.similarity_search(req.query, k=2)

    if not docs:
        log.warning(f"[RAG] no matching docs found")
        return {
            "query": req.query,
            "answer": "Not found in document.",
            "mode": "rag",
            "source": []
        }

    # extract chunks → cheap method (no LLM call for explanation)
    merged = "\n".join(d.page_content[:400] for d in docs)

    # Extract file + page metadata
    sources = []
    for d in docs:
        src = d.metadata.get("source", "unknown")
        page = d.metadata.get("page", None)
        sources.append({"file": src, "page": page})
        log.info(f"[RAG] match -> file='{src}', page='{page}'")
    return {
        "query": req.query,
        "answer": merged,
        "mode": "rag",
        "source": sources
    }



@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    log.info(f"[UPLOAD] received file='{file.filename}'")
    temp_path = f"./temp/{file.filename}"

    with open(temp_path, "wb") as f:
        f.write(await file.read())

    add_document_to_vectordb(temp_path)
    log.info(f"[EMBED] stored + embedded='{file.filename}'")

    return {"message": "File uploaded & embedded successfully!"}


@app.get("/")
async def home():
    return {"message": "AI Agent + RAG Backend Running"}