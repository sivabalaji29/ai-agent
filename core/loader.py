import os
from dotenv import load_dotenv
from langchain_openai import AzureOpenAIEmbeddings, AzureChatOpenAI
from langchain_community.document_loaders import PyMuPDFLoader, Docx2txtLoader, TextLoader


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "..", ".env"))

AZURE_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
EMBED_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
CHAT_DEPLOYMENT = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT")


def build_embeddings():
    return AzureOpenAIEmbeddings(
        azure_endpoint=AZURE_ENDPOINT,
        azure_deployment=EMBED_DEPLOYMENT,
        api_key=AZURE_KEY,
        openai_api_version=AZURE_API_VERSION
    )


def build_llm():
    return AzureChatOpenAI(
        azure_endpoint=AZURE_ENDPOINT,
        azure_deployment=CHAT_DEPLOYMENT,
        api_key=AZURE_KEY,
        openai_api_version=AZURE_API_VERSION
    )


def load_document(file_path: str):
    ext = file_path.lower()

    if ext.endswith(".pdf"):
        loader = PyMuPDFLoader(file_path)

    elif ext.endswith(".docx"):
        
        loader = Docx2txtLoader(file_path)

    elif ext.endswith(".txt"):
        
        loader = TextLoader(file_path, encoding="utf-8")

    else:
        raise Exception(f"Unsupported file type: {ext}")

    docs = loader.load()

    # Patch missing metadata (important for source)
    for d in docs:
        d.metadata.setdefault("source", os.path.basename(file_path))

    return docs

