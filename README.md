# Adaptive AI-Powered Knowledge Retrieval and Assistance System

Ask questions about a PDF. A local LLM (Ollama) answers **only** from the PDF's content,
shows the page it used, and says "not available" when the PDF does not contain the answer.
Users can rate answers with 👍/👎, and the app remembers recent chat for follow-up questions.

## How it works

```
PDF -> text per page -> chunks -> embeddings -> in-memory index
Question -> embedding -> top 4 chunks -> score check
   score too low  -> "not available in the document"
   score ok       -> LLM answers from the chunks -> answer + page citation
```

## Setup (one time)

1. Install Python 3.10+ and the latest Ollama.
2. Download the two models:
   `ollama pull llama3.1:8b`  and  `ollama pull nomic-embed-text`
   (Check that it uses your GPU: run it once, then `ollama ps` should show "100% GPU".)
3. In this folder, create a virtual environment and install packages:

   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)
   source venv/bin/activate       (Mac/Linux)
   pip install -r requirements.txt
   ```

## Run

```
streamlit run app.py
```

1. Upload a PDF in the sidebar and click **Process PDF**.
2. Ask questions in the chat box.
3. Open "Details" under an answer to see the retrieved passages and similarity score.

## Tuning (all in `config.py`)

| Setting | What it does | If answers are bad |
|---|---|---|
| `SIMILARITY_THRESHOLD` | Minimum score to attempt an answer | Too many wrong "not found" -> lower it. LLM answers things not in the PDF -> raise it |
| `TOP_K` | Chunks sent to the LLM | Answers incomplete -> try 5-6 |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | Size of each piece | Try 500-1000 |
| `LLM_MODEL` | Which Ollama model | Try another 7-8B model, or a 3B one for speed |

## Project structure

```
app.py              Streamlit UI
config.py           All settings
core/pdf_loader.py  Extract text per page (PyMuPDF)
core/chunker.py     Split text into overlapping chunks
core/embedder.py    Text -> vectors (Ollama nomic-embed-text)
core/vector_store.py  Similarity search (numpy)
core/retriever.py   Top-k search + follow-up handling
core/llm.py         Prompt + Ollama call
core/feedback.py    SQLite storage for 👍/👎
tests/test_questions.md  Evaluation sheet for your report
```

## Known limitations

- Scanned PDFs (images) have no text and are not supported.
- Tables and images inside PDFs extract poorly.
- One PDF at a time.
