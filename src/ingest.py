import os
import glob
from pypdf import PdfReader
import docx
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from tqdm import tqdm

from src.config import DATA_DIR, DB_DIR, EMBEDDING_MODEL, COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP

def extract_pdf_pages(file_path: str) -> list[dict]:
    extracted_data = []
    file_name = os.path.basename(file_path)
    try:
        reader = PdfReader(file_path)
        for index, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                clean_text = " ".join(text.split())
                extracted_data.append({
                    "text": clean_text,
                    "metadata": {"source": file_name, "page": index + 1}
                })
    except Exception as e:
        print(f"Error reading PDF {file_name}: {e}")
    return extracted_data

def extract_docx_text(file_path: str) -> list[dict]:
    file_name = os.path.basename(file_path)
    try:
        doc = docx.Document(file_path)
        full_text = [para.text for para in doc.paragraphs if para.text.strip()]
        clean_text = " ".join(" ".join(full_text).split())
        return [{
            "text": clean_text,
            "metadata": {"source": file_name, "page": 1}
        }]
    except Exception as e:
        print(f"Error reading DOCX {file_name}: {e}")
        return []

def load_documents() -> list[dict]:
    pages = []
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"Created {DATA_DIR}. Please place documents inside.")
        return pages

    files = glob.glob(os.path.join(DATA_DIR, "*.*"))
    for file in tqdm(files, desc="Parsing Documents"):
        if file.endswith(".pdf"):
            pages.extend(extract_pdf_pages(file))
        elif file.endswith(".docx"):
            pages.extend(extract_docx_text(file))
    return pages

def chunk_extracted_pages(pages: list[dict]) -> list[dict]:
    chunks = []
    for page in pages:
        text = page["text"]
        metadata = page["metadata"]
        start = 0
        text_length = len(text)

        while start < text_length:
            end = min(start + CHUNK_SIZE, text_length)
            chunk_text = text[start:end]
            chunks.append({
                "text": chunk_text,
                "metadata": {
                    "source": metadata["source"],
                    "page": metadata["page"],
                    "chunk_range": f"{start}-{end}"
                }
            })
            start += (CHUNK_SIZE - CHUNK_OVERLAP)
    return chunks

def save_to_vector_db(chunks: list[dict]):
    if not chunks:
        print("No document chunks to process.")
        return

    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)

    client = chromadb.PersistentClient(path=DB_DIR)
    
    embedding_fn = SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL)
    
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"}
    )

    ids = [f"id_{i}" for i in range(len(chunks))]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    print("Embedding and storing in ChromaDB. The first run will download the model...")
    batch_size = 100
    for i in tqdm(range(0, len(chunks), batch_size), desc="Indexing"):
        collection.add(
            ids=ids[i:i+batch_size],
            documents=documents[i:i+batch_size],
            metadatas=metadatas[i:i+batch_size]
        )
    print(f"Successfully indexed {len(chunks)} chunks in the vector database.")

if __name__ == "__main__":
    print("Starting document ingestion pipeline...")
    raw_pages = load_documents()
    print(f"Extracted {len(raw_pages)} pages/documents.")
    document_chunks = chunk_extracted_pages(raw_pages)
    save_to_vector_db(document_chunks)
    print("Ingestion complete. You can now run the UI.")