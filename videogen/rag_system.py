"""
RAG System: Index project files, create embeddings, retrieve context for AI.
Uses ChromaDB vector store with ONNX MiniLM local embeddings (no API key needed).
"""
import os, json, hashlib
from pathlib import Path
from typing import List, Dict
import chromadb
from chromadb.config import Settings
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

RAG_DIR = Path(__file__).parent / "rag_store"
RAG_DIR.mkdir(exist_ok=True)

embedding_function = ONNXMiniLM_L6_V2()

chroma_client = chromadb.PersistentClient(
    path=str(RAG_DIR / "chroma_db"),
    settings=Settings(anonymized_telemetry=False)
)
collection = chroma_client.get_or_create_collection(
    name="project_docs",
    embedding_function=embedding_function
)

SUPPORTED_EXTENSIONS = {'.txt', '.md', '.py', '.js', '.json', '.csv', '.yaml', '.yml', '.cfg', '.conf', '.ini', '.toml'}

def chunk_text(text: str, filename: str, chunk_size: int = 500) -> List[Dict]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk_words = words[i:i + chunk_size]
        chunk_text = " ".join(chunk_words)
        chunk_id = hashlib.md5(f"{filename}:{i}".encode()).hexdigest()[:12]
        chunks.append({
            "id": chunk_id,
            "text": chunk_text,
            "metadata": {"source": filename, "chunk": i // chunk_size, "total_chunks": (len(words) // chunk_size) + 1}
        })
    return chunks

def index_file(filepath: str) -> int:
    path = Path(filepath)
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return 0
    try:
        text = path.read_text(encoding='utf-8', errors='ignore')
        chunks = chunk_text(text, path.name)
        if not chunks:
            return 0
        collection.add(
            ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            metadatas=[c["metadata"] for c in chunks]
        )
        return len(chunks)
    except Exception as e:
        print(f"Index error {filepath}: {e}", file=__import__('sys').stderr)
        return 0

def index_directory(dirpath: str, pattern: str = "**/*") -> Dict:
    path = Path(dirpath)
    if not path.exists():
        return {"indexed": 0, "files": 0, "error": "Path not found"}
    files = [f for f in path.glob(pattern) if f.is_file() and f.suffix.lower() in SUPPORTED_EXTENSIONS]
    total_chunks = 0
    for f in files:
        total_chunks += index_file(str(f))
    return {"indexed": total_chunks, "files": len(files)}

def query_rag(query: str, n_results: int = 5) -> List[Dict]:
    try:
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        docs = []
        for i in range(len(results["ids"][0])):
            docs.append({
                "text": results["documents"][0][i],
                "source": results["metadatas"][0][i].get("source", "unknown"),
                "relevance": 1.0 - (i / len(results["ids"][0])) if len(results["ids"][0]) > 0 else 0
            })
        return docs
    except Exception as e:
        return [{"text": f"Query failed: {e}", "source": "error", "relevance": 0}]

def index_status() -> Dict:
    try:
        count = collection.count()
        return {"total_chunks": count, "ready": count > 0}
    except:
        return {"total_chunks": 0, "ready": False}

def clear_index() -> None:
    try:
        chroma_client.delete_collection("project_docs")
        global collection
        collection = chroma_client.get_or_create_collection(name="project_docs")
    except:
        pass
