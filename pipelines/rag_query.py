import chromadb
from openai import OpenAI
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

# ── Clients ───────────────────────────────────────────────────────────────────
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

_embedder = SentenceTransformer("all-MiniLM-L6-v2")

# ── Prompts ───────────────────────────────────────────────────────────────────
RAG_SYSTEM_PROMPT = """You are an AI medical scribe assistant with access to a curated 
medical knowledge base. Answer the user's question using ONLY the context provided below.

Rules:
- Cite which document or source each part of your answer comes from
- If the context doesn't contain enough information, clearly state that
- Never fabricate medical facts, drug names, or statistics
- Structure your answer clearly with headers where appropriate
- Always end with: "⚠️ Please consult a licensed physician for medical advice."
"""

def get_embedding(text: str) -> list:
    return _embedder.encode(text).tolist()


def query_knowledge_base(question: str, collection_name: str = "medical_knowledge"):
    """
    Generator function — yields text chunks for streaming display in Streamlit.

    Usage in app.py:
        for chunk in query_knowledge_base(question, collection):
            full_response += chunk
            placeholder.markdown(full_response)
    """
    try:
        # ── Retrieve from ChromaDB ────────────────────────────────────────────
        chroma_client = chromadb.PersistentClient(path="./chroma_store")
        collection     = chroma_client.get_or_create_collection(collection_name)

        question_embedding = get_embedding(question)
        results = collection.query(
            query_embeddings=[question_embedding],
            n_results=3
        )

        # Build context string from retrieved chunks
        docs      = results.get("documents", [[]]) or [[]]
        metadatas = results.get("metadatas", [[]]) or [[]]

        docs      = docs[0] if docs else []
        metadatas = metadatas[0] if metadatas else []

        if not docs:
            yield "I don't have enough information in my knowledge base to answer this question.\n\n"
            yield "⚠️ Please consult a licensed physician for medical advice."
            return

        context = ""
        for i, (doc, meta) in enumerate(zip(docs, metadatas)):
            source = meta.get("source", meta.get("filename", "Unknown"))
            context += f"\n[Source {i+1} — {source}]:\n{doc}\n"

        # ── Stream from OpenRouter ────────────────────────────────────────────
        stream = client.chat.completions.create(
            model="qwen/qwen3.6-plus:free",
            messages=[
                {
                    "role": "system",
                    "content": RAG_SYSTEM_PROMPT + f"\n\nCONTEXT:\n{context}"
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            max_tokens=1500,
            stream=True                     # ← Streaming enabled
        )

        for chunk in stream:
            delta = chunk.choices[0].delta
            if delta and delta.content:
                yield delta.content         # ← Yield each token

    except Exception as e:
        yield f"\n\n❌ Error querying knowledge base: {str(e)}"