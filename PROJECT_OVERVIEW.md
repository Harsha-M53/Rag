# Adaptive AI-Powered Knowledge Retrieval and Assistance System
## Complete Project Architecture, Codebase Breakdown & Operations Manual

---

## Executive Summary

The **Adaptive RAG Assistant** is a self-contained, privacy-centric, and hallucination-resistant **Retrieval-Augmented Generation (RAG)** system designed to query PDF documents. It runs entirely on local hardware using **Ollama** for both dense vector embeddings and Large Language Model (LLM) inference.

### Key Highlights
- **100% Offline & Private:** No external API keys (OpenAI, Anthropic, etc.), no internet connectivity needed during inference, and zero third-party data leakage.
- **Ultra-Lightweight Architecture:** Implemented in pure Python without heavy, bloated orchestration frameworks (no LangChain, LlamaIndex, ChromaDB, or Pinecone). It relies strictly on **PyMuPDF**, **NumPy**, **Streamlit**, and **Ollama**.
- **Dual-Layered Anti-Hallucination Guardrails:**
  1. *Vector Cosine Similarity Gate:* Drops queries whose best retrieval score falls below a tuned similarity threshold before calling the LLM, saving GPU cycles and preventing out-of-domain answers.
  2. *Strict Prompting Guard:* Instructs the LLM to answer strictly from the retrieved document context or reply with `NOT_FOUND`.
- **Context-Aware Query Rewriting:** Automatically reformulates ambiguous, short follow-up prompts (e.g., *"explain more"*, *"why?"*) by attaching prior conversational context.
- **Auditable Citations:** Provides page-level citations for every answered query and an interactive inspector displaying exact text chunks and similarity scores.
- **Integrated Feedback Loop:** In-app thumbs up / thumbs down voting saved directly to an embedded SQLite database (`feedback.db`), accompanied by dashboard metrics and bad-query tracking.

---

## Project Directory & File Manifest

The workspace is structured cleanly into functional layers:

```
adaptive-rag-assistant/
│
├── app.py                   # Streamlit web application & user interface coordinator
├── config.py                # Centralized system configurations and tuning hyperparameters
├── requirements.txt         # Minimal Python project dependencies
├── README.md                # Quickstart guide and overview
├── PROJECT_OVERVIEW.md      # Comprehensive end-to-end system documentation (this file)
│
├── core/                    # Core engineering modules
│   ├── __init__.py          # Core package marker
│   ├── pdf_loader.py        # PDF text extractor with page-number attribution (PyMuPDF)
│   ├── chunker.py           # Sentence-aware sliding window text partitioner
│   ├── embedder.py          # Batch vector embedding generator using Ollama
│   ├── vector_store.py      # In-memory NumPy vector index with cosine similarity search
│   ├── retriever.py         # Search query formulation and top-k chunk retrieval
│   ├── llm.py               # Prompt formatting, conversational history, and Ollama LLM caller
│   └── feedback.py          # SQLite persistence layer for user ratings and metrics
│
├── data/                    # Data storage directory (persisted locally)
│   ├── feedback.db          # SQLite database storing feedback logs
│   └── uploads/             # Storage folder for uploaded PDF files
│       └── Module-2-chapter-3.pdf  # Sample document
│
├── tests/                   # Verification and testing resources
│   └── test_questions.md    # Systematic evaluation sheet and threshold calibration guide
│
└── venv/                    # Python virtual environment (ignored from VCS)
```

---

## System Architecture & End-to-End Workflow

The diagram below details the entire data flow from document ingestion to question answering and feedback collection:

```mermaid
flowchart TD
    subgraph INGESTION["1. Document Ingestion & Indexing Pipeline"]
        A["User Uploads PDF"] --> B["core/pdf_loader.py<br/>Extract text per page (PyMuPDF)"]
        B --> C["core/chunker.py<br/>Sentence-boundary chunking<br/>(size: 700, overlap: 100)"]
        C --> D["core/embedder.py<br/>Batch Ollama embedding<br/>('nomic-embed-text' + L2 Normalize)"]
        D --> E["core/vector_store.py<br/>Build in-memory VectorStore"]
    end

    subgraph QUERY["2. Query Processing & Retrieval Pipeline"]
        F["User Enters Question"] --> G["core/retriever.py<br/>build_search_query()"]
        G -- "Short query (<6 words)" --> H["Prepend previous user query"]
        G -- "Full query" --> I["Use raw query"]
        H --> J["core/embedder.py<br/>Embed query with 'search_query:' prefix"]
        I --> J
        J --> K["core/vector_store.py<br/>Cosine Similarity Matrix Multiply<br/>scores = vectors @ query_vector"]
        K --> L["Extract Top-K Chunks (TOP_K=4)"]
    end

    subgraph VERIFICATION["3. Dual-Layer Verification & Generation"]
        L --> M{"Best Score >= SIMILARITY_THRESHOLD?<br/>(Default: 0.50)"}
        M -- "No (Score < 0.50)" --> N["Return NOT_FOUND_MESSAGE<br/>(Skip LLM invocation)"]
        M -- "Yes (Score >= 0.50)" --> O["core/llm.py<br/>Assemble Prompt + Context + History"]
        O --> P["Invoke Ollama LLM<br/>('llama3.2', Temp: 0.1, Ctx: 4096)"]
        P --> Q{"LLM Response contains 'NOT_FOUND'?"}
        Q -- "Yes" --> N
        Q -- "No" --> R["Display Answer + Page Citations + Details"]
    end

    subgraph FEEDBACK["4. Feedback & Analytics Loop"]
        R --> S["User clicks 👍 or 👎"]
        S --> T["core/feedback.py<br/>Insert into SQLite 'feedback.db'"]
        T --> U["Update Sidebar Metrics & Negative Question Review"]
    end
```

---

## Detailed Codebase & Module Walkthrough

### 1. `config.py` — Central Configuration Hub

All tunable parameters, model names, paths, and guardrail thresholds are centralized in [config.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/config.py):

| Variable | Current Value | Functional Purpose |
|---|---|---|
| `BASE_DIR` | Auto-resolved | Absolute path to the project root directory |
| `DATA_DIR` | `<BASE_DIR>/data` | Root folder for databases and uploaded files |
| `UPLOAD_DIR` | `<DATA_DIR>/uploads` | Where raw uploaded PDFs are stored on disk |
| `DB_PATH` | `<DATA_DIR>/feedback.db` | Path to the SQLite user feedback database |
| `LLM_MODEL` | `"llama3.2:latest"` | Ollama model identifier for answer generation |
| `EMBED_MODEL` | `"nomic-embed-text:latest"` | Ollama model identifier for text vectorization |
| `CHUNK_SIZE` | `700` | Target character length for text chunks |
| `CHUNK_OVERLAP` | `100` | Overlapping character boundary between adjacent chunks |
| `TOP_K` | `4` | Number of most relevant chunks passed to the LLM |
| `SIMILARITY_THRESHOLD` | `0.50` | Minimum cosine similarity required to trigger LLM answer generation |
| `TEMPERATURE` | `0.1` | Low sampling temperature for factual, deterministic outputs |
| `NUM_CTX` | `4096` | Context window size for Ollama inference in tokens |
| `HISTORY_TURNS` | `3` | Number of past dialogue turns maintained in conversation history |
| `NOT_FOUND_MESSAGE` | `"This information is not available..."` | Standard response when information is absent |

---

### 2. `core/pdf_loader.py` — Page-Aware Document Parsing

Located at [core/pdf_loader.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/pdf_loader.py).

* **Technology:** PyMuPDF (`fitz`).
* **Responsibility:** Opens the PDF file, iterates through every page (1-indexed), cleans whitespace, and returns a list of tuples: `[(page_number, text), ...]`.
* **Key Logic:**
  ```python
  def load_pdf(path):
      pages = []
      with fitz.open(path) as doc:
          for number, page in enumerate(doc, start=1):
              text = page.get_text().strip()
              if text:
                  pages.append((number, text))
      return pages
  ```
* **Why it matters:** Preserving the original page number during extraction ensures that citations remain completely accurate all the way through to the final user interface.

---

### 3. `core/chunker.py` — Sentence-Aware Text Splitting

Located at [core/chunker.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/chunker.py).

* **Responsibility:** Splits page text into overlapping windows without abruptly cutting words or sentences.
* **Key Functions:**
  - `split_text(text, size, overlap)`:
    1. Normalizes multi-line whitespace and line-breaks (`" ".join(text.split())`).
    2. Takes an initial window of `size` characters.
    3. Looks backward for a period followed by space (`. `) in the second half of the chunk (`> start + size // 2`). If found, it breaks at the sentence end.
    4. If no sentence break is found, it looks backward for a whitespace (` `) to avoid cutting words in half.
    5. Slides forward by `end - overlap`, guaranteeing contiguous semantic context across chunks.
  - `split_pages(pages)`:
    Runs `split_text` over each page and constructs dictionaries containing metadata:
    `{"text": piece, "page": page_number}`.

---

### 4. `core/embedder.py` — Dense Vector Generation & Normalization

Located at [core/embedder.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/embedder.py).

* **Technology:** `ollama.embed` with model `nomic-embed-text`.
* **Responsibility:** Converts chunks and search queries into normalized 768-dimensional dense vectors.
* **Key Features:**
  - **Task-Specific Prefixes:** Nomic Embed Text requires specific asymmetric prefixes:
    - Documents: `search_document: <text>`
    - Queries: `search_query: <text>`
  - **Batching:** Embeds documents in batches of 32 (`BATCH_SIZE = 32`) to prevent Ollama payload overloads.
  - **L2 Unit Normalization:**
    ```python
    vectors = np.array(vectors, dtype=np.float32)
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.maximum(norms, 1e-12)
    ```
    *Mathematical Advantage:* Once vectors have unit length ($\|v\| = 1$), the cosine similarity between two vectors $u$ and $v$ simplifies to their simple dot product:
    $$\text{Cosine Similarity} = \frac{u \cdot v}{\|u\| \|v\|} = u \cdot v$$

---

### 5. `core/vector_store.py` — High-Performance In-Memory Search Index

Located at [core/vector_store.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/vector_store.py).

* **Technology:** Pure NumPy array operations.
* **Responsibility:** Manages the in-memory chunk repository and performs vector similarity searches without external database overhead.
* **Key Class & Methods:**
  ```python
  class VectorStore:
      def __init__(self, chunks, vectors):
          self.chunks = chunks
          self.vectors = np.asarray(vectors)

      def search(self, query_vector, k):
          scores = self.vectors @ query_vector          # Fast matrix-vector product
          best = np.argsort(scores)[::-1][:k]           # Top-K indices sorted descending
          return [{**self.chunks[i], "score": float(scores[i])} for i in best]
  ```
* **Performance:** For a typical PDF of 50–200 pages (generating 200–800 chunks), a NumPy matrix multiplication executes in under 2 milliseconds, making a dedicated vector database unnecessary.

---

### 6. `core/retriever.py` — Adaptive Retrieval Coordinator

Located at [core/retriever.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/retriever.py).

* **Responsibility:** Formulates queries, triggers embeddings, queries the vector store, and returns the top chunks along with the highest match score.
* **Adaptive Follow-Up Query Resolution (`build_search_query`):**
  When users ask follow-up questions like *"can you explain that in detail?"* or *"why does this happen?"*, the standalone sentence lacks semantic keywords.
  - The retriever inspects query length: if `len(question.split()) < 6` and conversation history exists, it retrieves the previous user question and prepends it:
    ```python
    def build_search_query(question, history):
        if history and len(question.split()) < 6:
            previous = [m["content"] for m in history if m["role"] == "user"]
            if previous:
                return previous[-1] + " " + question
        return question
    ```
  - This ensures semantic retrieval continues focusing on the relevant subject matter.

---

### 7. `core/llm.py` — Prompt Engineering & Generation Interface

Located at [core/llm.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/llm.py).

* **Technology:** `ollama.chat` with `llama3.2` (or `llama3.1:8b`).
* **Responsibility:** Formats context, integrates conversation memory, and sends instructions to Ollama.
* **System Prompt Guardrails:**
  ```text
  You are a question-answering assistant for one PDF document.
  Rules:
  1. Answer ONLY from the CONTEXT provided in the user message. Never use outside knowledge.
  2. If the CONTEXT does not contain the answer, reply with exactly: NOT_FOUND
  3. Be accurate and concise. Do not mention the word "context" in your answer.
  4. Use the earlier chat only to understand follow-up questions.
  ```
* **Prompt Assembly (`build_messages`):**
  - Formats each chunk with its source page header: `[Page X]\n<text>`.
  - Appends recent conversation turns up to `config.HISTORY_TURNS * 2` messages.
  - Structures user input as:
    ```text
    CONTEXT:
    [Page 3]
    ...
    [Page 4]
    ...

    QUESTION: <user query>
    ```
* **Post-Processing:** If the model outputs `NOT_FOUND`, the function returns the user-friendly `config.NOT_FOUND_MESSAGE`.

---

### 8. `core/feedback.py` — SQLite Audit & Feedback Storage

Located at [core/feedback.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/core/feedback.py).

* **Technology:** SQLite 3 (`data/feedback.db`).
* **Responsibility:** Stores user ratings, maintains query history, and calculates analytics.
* **Database Schema:**
  ```sql
  CREATE TABLE IF NOT EXISTS feedback (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      time TEXT,            -- ISO-8601 timestamp (e.g., 2026-11-12T23:56:25)
      question TEXT,        -- The prompt submitted by the user
      answer TEXT,          -- The response generated by the system
      rating INTEGER,       -- 1 for Helpful (👍), -1 for Not Helpful (👎)
      score REAL            -- The maximum cosine similarity score from retrieval
  );
  ```
* **Analytics Functions:**
  - `get_stats()`: Counts total thumbs up vs. thumbs down.
  - `get_bad_questions(limit=5)`: Extracts recent queries flagged as unhelpful (👎) for inspection and threshold calibration.

---

### 9. `app.py` — Streamlit Frontend Application

Located at [app.py](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/app.py).

* **User Interface Layout:**
  - **Sidebar:**
    - PDF file uploader (`st.file_uploader`) accepting `.pdf`.
    - **Process PDF** button triggering extraction, chunking, embedding, and vector indexing.
    - Active document indicator.
    - Chat history reset button (`Clear chat`).
    - Real-time feedback metrics displaying count of 👍 vs 👎 and an expandable list of recent unhelpful queries.
  - **Main Chat Area:**
    - Conversation history display (`st.chat_message`).
    - Assistant message display with page citations: `Source: page X, Y`.
    - Interactive **Details** expander showing:
      - Best similarity score vs. configured threshold.
      - Full text of all top retrieved chunks with individual match scores and page origins.
    - Thumbs up (👍) / Thumbs down (👎) interactive rating buttons.
    - Interactive `st.chat_input` with intelligent disabling until a document has been successfully processed.

---

## Prerequisites and Installation Guide

### 1. System Requirements
- **OS:** Windows 10/11, macOS, or Linux.
- **Python:** Version 3.10 or higher.
- **Ollama:** Installed and running locally ([ollama.com](https://ollama.com)).
- **Hardware Recommendation:**
  - 8 GB RAM minimum (16 GB recommended).
  - Dedicated GPU (NVIDIA with CUDA or Apple Silicon) recommended for sub-second responses. (CPU inference works but is slower).

### 2. Pull Required Ollama Models
Open your terminal and run:
```bash
# Pull the embedding model (approx 274 MB)
ollama pull nomic-embed-text

# Pull the primary LLM (approx 2.0 GB for 3.2:3b or 4.7 GB for 3.1:8b)
ollama pull llama3.2:latest
```

Verify the models are available:
```bash
ollama list
```

*(Optional)* Verify GPU offloading: Run a test prompt in Ollama and check `ollama ps`:
```bash
ollama run llama3.2 "Hello"
ollama ps
# Look for "100% GPU" under Processor column
```

### 3. Virtual Environment & Dependencies Setup
From the root of this project:

**On Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

**On Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Content of `requirements.txt`:
- `streamlit`
- `pymupdf`
- `numpy`
- `ollama`

---

## How to Run and Operate the Application

1. **Ensure Ollama is running in the background.**
2. **Launch the Streamlit web application:**
   ```powershell
   streamlit run app.py
   ```
3. **Open the browser interface:**
   By default, Streamlit will open `http://localhost:8501`.
4. **Step-by-Step Usage:**
   - On the left sidebar, click **Browse files** and select your PDF.
   - Click the primary **Process PDF** button.
   - Wait for the spinner (*"Reading and indexing the PDF..."*) to complete. The app will confirm: `Ready! Indexed X chunks.`
   - Type your question in the chat input at the bottom and press Enter.
   - Review the response, check the page citations, expand **Details** to see chunk text and similarity scores, and rate the response with 👍 or 👎.

---

## Evaluation, Benchmarking & Threshold Tuning

The repository includes a dedicated evaluation framework at [tests/test_questions.md](file:///C:/Users/harsh/Downloads/data/adaptive-rag-assistant/tests/test_questions.md).

### The Calibration Process
To calibrate the system for a new domain or document collection:
1. Select a representative PDF document.
2. Formulate 20–30 test questions divided across three categories:
   - **Direct questions (~12):** Explicitly stated in a single paragraph.
   - **Multi-part questions (~6):** Requiring synthesis of multiple pages.
   - **Out-of-document questions (~8):** Questions about topics absent from the document.
3. Run each query and record the **Best Score** from the Details expander.
4. Optimal Threshold Formula:
   $$\text{Threshold} \in \left(\max(\text{Scores}_{\text{Not-in-PDF}}),\; \min(\text{Scores}_{\text{Answerable}})\right)$$
   - If answerable questions return *"This information is not available..."*, **decrease** `SIMILARITY_THRESHOLD` in `config.py` (e.g., from `0.50` to `0.42`).
   - If the system attempts to answer questions not present in the PDF, **increase** `SIMILARITY_THRESHOLD` (e.g., from `0.50` to `0.58`).

---

## Design Trade-Offs and Limitations

| Feature / Aspect | Implementation Choice | Trade-Off / Limitation |
|---|---|---|
| **Vector Index** | In-Memory NumPy (`VectorStore`) | Extremely fast and requires zero setup, but index is transient and rebuilt on each PDF upload. |
| **PDF Parser** | Text Extraction via PyMuPDF | Fast and reliable for text-based PDFs; scanned PDFs (pure images without OCR) and complex rasterized tables cannot be extracted. |
| **Document Scope** | Single PDF at a time | Focused session state; cross-document search across multiple simultaneous PDFs is not supported without re-indexing. |
| **Model Hosting** | Local via Ollama | Full privacy and zero API costs; requires local memory/compute (RAM/VRAM). |

---

## Summary Checklist for Running

To verify your environment is completely ready:
1. [x] Python virtual environment activated (`venv`).
2. [x] Packages installed (`streamlit`, `pymupdf`, `numpy`, `ollama`).
3. [x] Ollama running with `nomic-embed-text` and `llama3.2` pulled.
4. [x] Command executed: `streamlit run app.py`.
5. [x] Open `http://localhost:8501`, upload PDF, click **Process PDF**, and start asking questions!
