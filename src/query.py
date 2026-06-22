import os
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from google import genai
from dotenv import load_dotenv

from config import DB_DIR, EMBEDDING_MODEL, GENERATION_MODEL, COLLECTION_NAME

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

def query_rag_pipeline(user_query: str, k: int = 3) -> dict:
    if not os.path.exists(DB_DIR):
        return {"error": "Database not found. Please run ingest.py first."}

    client = chromadb.PersistentClient(path=DB_DIR)
    
    embedding_fn = SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL)

    try:
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=embedding_fn
        )
    except Exception:
        return {"error": "Collection not found. Please run ingest.py first."}

    results = collection.query(
        query_texts=[user_query],
        n_results=k
    )

    if not results['documents'] or not results['documents'][0]:
        return {"answer": "I cannot find the answer in the provided documents.", "citations": []}

    context_blocks = []
    citations = []

    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
        source_name = meta['source']
        page_num = meta['page']
        citation_str = f"Source: {source_name}, Page: {page_num}"
        
        if citation_str not in citations:
            citations.append(citation_str)
        context_blocks.append(f"[{citation_str}]\nContext: {doc}")

    context_payload = "\n\n---\n\n".join(context_blocks)

    system_prompt = (
        "You are a professional, accurate document Q&A assistant. "
        "Answer the user's question using ONLY the provided document context below. "
        "Cite the sources (filenames and pages) inline next to facts you cite. "
        "If the answer cannot be found in the context, clearly state: "
        "'I am sorry, but the provided documents do not contain the answer to your question.' "
        "Do not make up facts or use external knowledge sources."
    )

    prompt = (
        f"{system_prompt}\n\n"
        f"CONTEXT INFORMATION:\n{context_payload}\n\n"
        f"USER QUESTION: {user_query}\n\n"
        f"GROUNDED ANSWER:"
    )

    try:
        genai_client = genai.Client(api_key=api_key)
        clean_model_name = GENERATION_MODEL.replace("models/", "")
        
        response = genai_client.models.generate_content(
            model=clean_model_name,
            contents=prompt
        )
        return {
            "answer": response.text,
            "citations": citations,
            "raw_context": results['documents'][0]
        }
    except Exception as e:
        return {"error": f"Error generating answer: {str(e)}"}