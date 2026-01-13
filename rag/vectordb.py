import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores.faiss import FAISS
from core.loader import load_document, build_embeddings

STORAGE_PATH = "./storage/vectordb/"
SAMPLE_DOCS_PATH = "./sample_docs/"
os.makedirs(STORAGE_PATH, exist_ok=True)
os.makedirs("./temp", exist_ok=True)


def preload_sample_documents():
    if not os.path.exists(SAMPLE_DOCS_PATH):
        return
    
    files = os.listdir(SAMPLE_DOCS_PATH)
    if not files:
        return

    embeddings = build_embeddings()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

    docs = []
    for f in files:
        docs.extend(load_document(os.path.join(SAMPLE_DOCS_PATH, f)))

    chunks = splitter.split_documents(docs)
    vectordb = FAISS.from_documents(chunks, embeddings)
    vectordb.save_local(os.path.join(STORAGE_PATH, "sample_db"))


def load_vectordb():
    db_files = os.listdir(STORAGE_PATH)
    if not db_files:
        return None

    latest = db_files[-1]  # last saved DB
    embeddings = build_embeddings()
    return FAISS.load_local(
        os.path.join(STORAGE_PATH, latest),
        embeddings,
        allow_dangerous_deserialization=True
    )


def add_document_to_vectordb(file_path):
    embeddings = build_embeddings()
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=150)

    docs = load_document(file_path)
    chunks = splitter.split_documents(docs)

    existing_db = load_vectordb()

    if existing_db:
        existing_db.add_documents(chunks)
        existing_db.save_local(os.path.join(STORAGE_PATH, "user_db"))
    else:
        vectordb = FAISS.from_documents(chunks, embeddings)
        vectordb.save_local(os.path.join(STORAGE_PATH, "user_db"))
