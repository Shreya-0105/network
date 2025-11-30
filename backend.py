# backend.py - Offline RAG using Ollama + Chroma + Local Embeddings
import os
import requests
import pdfplumber
from dotenv import load_dotenv
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer

# Load .env
load_dotenv()

PDF_FOLDER = "pdfs"
CHROMA_DIR = "chroma_db"

# Select local Ollama model
OLLAMA_MODEL = "llama3.1:8b"
OLLAMA_URL = "http://localhost:11434/api/chat"

# Local embedding model (no API cost)
embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


# -------------------------
# Load PDFs
# -------------------------
def load_pdfs():
    texts = []
    if not os.path.exists(PDF_FOLDER):
        os.makedirs(PDF_FOLDER)
    for fname in os.listdir(PDF_FOLDER):
        if fname.lower().endswith(".pdf"):
            try:
                with pdfplumber.open(os.path.join(PDF_FOLDER, fname)) as pdf:
                    content = "\n".join(page.extract_text() or "" for page in pdf.pages)
                texts.append((fname, content))
            except:
                continue
    return texts


# -------------------------
# Embeddings
# -------------------------
def embed(texts):
    return embedder.encode(texts).tolist()


# -------------------------
# Vector DB
# -------------------------
def get_chroma():
    db = PersistentClient(path=CHROMA_DIR)
    try:
        return db.get_collection("knowledge")
    except:
        return db.create_collection("knowledge")


# -------------------------
# Index PDFs into ChromaDB
# -------------------------
def index_pdfs():
    coll = get_chroma()
    pdfs = load_pdfs()

    for fname, text in pdfs:
        chunks = [text[i:i + 900] for i in range(0, len(text), 900)]
        embeddings = embed(chunks)

        ids = [f"{fname}-{i}" for i in range(len(chunks))]
        metas = [{"source": fname, "chunk": i} for i in range(len(chunks))]

        try:
            coll.add(
                documents=chunks,
                embeddings=embeddings,
                metadatas=metas,
                ids=ids
            )
        except:
            pass

    return "📌 PDFs indexed successfully!"


# -------------------------
# Chat with Ollama API
# -------------------------
def ollama_chat(prompt):
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False  # Avoid JSON streaming issues
    }

    resp = requests.post(OLLAMA_URL, json=payload)

    if resp.status_code != 200:
        return f"❌ Ollama Error {resp.status_code}: {resp.text}"

    data = resp.json()

    # Standard Ollama chat format
    if "message" in data and "content" in data["message"]:
        return data["message"]["content"]

    # Fallback for other formats
    return str(data)


# -------------------------
# RAG Answer Generation
# -------------------------
def answer(query):
    coll = get_chroma()
    q_emb = embed([query])[0]

    result = coll.query(
        query_embeddings=[q_emb],
        n_results=3,
        include=["documents", "metadatas"]
    )

    if not result["documents"]:
        return "⚠️ No indexed knowledge found. Please upload PDFs first."

    context = "\n\n---\n\n".join(result["documents"][0])

    prompt = f"""
You are a professional Network Security Assistant.

Use ONLY this knowledge from uploaded PDFs:
{context}

Question: {query}

Rules:
- Provide clear, correct explanation
- Cite the source PDF names
- If information missing, say "Information not found in the provided documents"
"""

    return ollama_chat(prompt)
