# 📚 Document Q&A Bot

A local Retrieval-Augmented Generation (RAG) application that lets you ask natural language questions about your own documents. All answers are grounded strictly in your uploaded files — no external knowledge, no hallucinations.

---

## ✨ Features

- **Multi-format support** — Ingest PDF and DOCX files out of the box
- **Local embeddings** — Uses `all-MiniLM-L6-v2` via SentenceTransformers; no embedding API costs
- **Persistent vector store** — ChromaDB stores your indexed chunks locally under `db/`
- **Gemini-powered answers** — Queries are answered by Google Gemini 2.5 Flash, constrained to your document context
- **Inline citations** — Every answer includes the source filename and page number
- **Interactive chat UI** — Streamlit chat interface with session history and a sidebar admin panel
- **One-click re-indexing** — Add new files to `data/` and re-index from the UI without restarting

---

## 🏗️ Architecture

```
Your Documents (PDF / DOCX)
        │
        ▼
  [ingest.py] ──► Text Extraction ──► Chunking (1000 chars / 200 overlap)
        │
        ▼
  SentenceTransformer Embeddings (all-MiniLM-L6-v2)
        │
        ▼
  ChromaDB  (persisted locally in db/)
        │
        ▼
  [query.py] ──► Embed User Query ──► Cosine Similarity Search ──► Top-K Chunks
        │
        ▼
  Gemini 2.5 Flash  ──► Grounded Answer + Citations
        │
        ▼
  [main.py]  ──► Streamlit Chat UI
```

---

## 📁 Project Structure

```
document-qa-bot/
├── .env                  # API keys (never commit this)
├── .gitignore            # Ignores venv/, .env, db/, __pycache__/
├── README.md             # This file
├── requirements.txt      # Python dependencies
├── data/                 # Drop your source documents here
│   ├── business_doc.pdf
│   ├── science_paper.pdf
│   └── factsheet.docx
├── db/                   # Auto-created; holds ChromaDB vector data
└── src/
    ├── __init__.py
    ├── config.py         # Paths, model names, chunking constants
    ├── ingest.py         # Ingestion pipeline (parse → chunk → embed → store)
    ├── query.py          # Query pipeline (embed → retrieve → generate)
    └── main.py           # Streamlit UI entry point
```

---

## ⚙️ Prerequisites

- Python **3.10 or higher**
- A **Google Gemini API key** — get one free at [aistudio.google.com](https://aistudio.google.com/)
- Internet access for the first run (to download the embedding model weights, ~90 MB)

---

## 🚀 Installation

**1. Clone the repository**

```bash
git clone https://github.com/your-username/document-qa-bot.git
cd document-qa-bot
```

**2. Create and activate a virtual environment**

```bash
# macOS / Linux
python -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

---

## 🔑 Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
```

> **Never commit `.env` to version control.** It is already listed in `.gitignore`.

All other settings (model names, chunk size, collection name) are in `src/config.py`:

| Constant | Default | Description |
|---|---|---|
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Local HuggingFace embedding model |
| `GENERATION_MODEL` | `gemini-2.5-flash` | Gemini model used for answer generation |
| `CHUNK_SIZE` | `1000` | Characters per text chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between consecutive chunks |
| `COLLECTION_NAME` | `document_knowledge_base` | ChromaDB collection name |

---

## 📄 Adding Your Documents

Copy your source files into the `data/` directory:

```bash
cp /path/to/your/report.pdf data/
cp /path/to/your/notes.docx data/
```

Supported formats: `.pdf`, `.docx`

---

## ▶️ Usage

### Step 1 — Ingest your documents

Run this once after adding or updating files in `data/`:

```bash
python -m src.ingest
```

This will:
- Parse all PDF and DOCX files in `data/`
- Split the text into overlapping chunks
- Generate embeddings locally using SentenceTransformers
- Persist everything to `db/` via ChromaDB

> The first run downloads the embedding model (~90 MB). Subsequent runs are fast.

### Step 2 — Launch the chat UI

```bash
streamlit run src/main.py
```

The app opens at `http://localhost:8501` in your browser.

### Step 3 — Ask questions

Type any question in the chat box. The app will:
1. Embed your query using the same local model
2. Retrieve the top-K most relevant chunks from ChromaDB
3. Send the chunks + your question to Gemini 2.5 Flash
4. Return a grounded answer with inline source citations

Use the **sidebar** to:
- Adjust how many reference chunks are retrieved (1–5)
- Trigger a full re-index when new documents are added

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| UI | [Streamlit](https://streamlit.io/) |
| Embeddings | [SentenceTransformers](https://www.sbert.net/) — `all-MiniLM-L6-v2` |
| Vector Store | [ChromaDB](https://www.trychroma.com/) (persistent, local) |
| LLM | [Google Gemini 2.5 Flash](https://ai.google.dev/) via `google-genai` |
| PDF parsing | [pypdf](https://pypdf.readthedocs.io/) |
| DOCX parsing | [python-docx](https://python-docx.readthedocs.io/) |
| Env management | [python-dotenv](https://pypi.org/project/python-dotenv/) |

---

## 🔒 Privacy & Data

- Your documents **never leave your machine** during ingestion or retrieval.
- Only the retrieved text chunks and your question are sent to the Gemini API for answer generation.
- The vector database is stored entirely in the local `db/` directory.

---

## 🛠️ Troubleshooting

**"Database not found" error**
Run `python -m src.ingest` before starting the UI.

**"Collection not found" error**
The `db/` directory exists but is empty or corrupted. Delete `db/` and re-run ingestion.

**Gemini API errors**
Verify that `GEMINI_API_KEY` is correctly set in your `.env` file and that the key is active.

**No text extracted from a PDF**
Some PDFs are image-based (scanned). These require OCR preprocessing (not included) before ingestion.

**Slow first run**
The SentenceTransformer model is downloaded once on first use. Subsequent runs load from cache and are significantly faster.

---

## 📝 .gitignore Reference

Ensure your `.gitignore` includes at minimum:

```
.env
venv/
db/
__pycache__/
*.pyc
.DS_Store
```

---
