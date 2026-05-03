import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import os

_embedder = SentenceTransformer("all-MiniLM-L6-v2")

def get_embedding(text: str) -> list:
    return _embedder.encode(text).tolist()

def chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> list:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def ingest_pdf(pdf_path: str, collection_name: str = "medical_knowledge"):
    """
    Extract text from a PDF, chunk it, embed it, and store in ChromaDB.

    Called in app.py Tab 1 after saving the uploaded file to a temp path.
    The seek(0) fix must be applied in app.py before writing to tempfile.
    """
    chroma_client = chromadb.PersistentClient(path="./chroma_store")
    collection    = chroma_client.get_or_create_collection(collection_name)

    # Extract text from all pages
    reader    = PdfReader(pdf_path)
    full_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text += text + "\n"

    if not full_text.strip():
        raise ValueError(
            "Could not extract text from this PDF. "
            "It may be a scanned image PDF. "
            "Please ensure the PDF contains selectable text."
        )

    filename = os.path.basename(pdf_path)
    chunks   = chunk_text(full_text)

    for i, chunk in enumerate(chunks):
        chunk_id = f"{filename}_chunk_{i}"

        # Skip if already indexed
        try:
            existing = collection.get(ids=[chunk_id])
            if existing["ids"]:
                continue
        except Exception:
            pass

        embedding = get_embedding(chunk)
        collection.add(
            documents=[chunk],
            embeddings=[embedding],
            ids=[chunk_id],
            metadatas=[{
                "source":   "Patient Document",
                "filename": filename,
                "chunk":    i
            }]
        )

    return len(chunks)