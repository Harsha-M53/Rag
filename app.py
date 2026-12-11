import os
import streamlit as st
import config
from core import feedback
from core.chunker import split_pages
from core.embedder import embed_texts
from core.llm import generate_answer
from core.pdf_loader import load_pdf
from core.retriever import retrieve
from core.vector_store import VectorStore

st.set_page_config(page_title="Adaptive RAG Assistant", page_icon="📑", layout="wide")
feedback.init_db()

st.markdown(
    """<style>
    #MainMenu, footer, .stAppDeployButton {display: none;}
    header[data-testid="stHeader"] {background: transparent;}
    .block-container {max-width: 860px; padding-top: 2rem; padding-bottom: 4rem;}
    </style>""",
    unsafe_allow_html=True,
)

for key, val in [("messages", []), ("store", None), ("doc_name", None), ("doc_stats", None)]:
    st.session_state.setdefault(key, val)


def index_pdf(uploaded):
    os.makedirs(config.UPLOAD_DIR, exist_ok=True)
    path = os.path.join(config.UPLOAD_DIR, uploaded.name)
    with open(path, "wb") as f:
        f.write(uploaded.getbuffer())

    pages = load_pdf(path)
    chunks = split_pages(pages)
    if not chunks:
        return None, 0, 0
    return VectorStore(chunks, embed_texts([c["text"] for c in chunks])), len(pages), len(chunks)


def rate(index, value):
    msg = st.session_state.messages[index]
    feedback.save_feedback(msg["question"], msg["content"], value, msg.get("score"))
    msg["rating"] = value


# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### 📑 Document Workspace")
    uploaded = st.file_uploader("Upload PDF", type="pdf", label_visibility="collapsed")

    if uploaded and st.button("Process & Index PDF", type="primary", use_container_width=True):
        with st.spinner("Indexing document..."):
            store, n_pages, n_chunks = index_pdf(uploaded)
        if store is None:
            st.error("No extractable text found (scanned PDFs are not supported).")
        else:
            st.session_state.update(store=store, doc_name=uploaded.name, doc_stats=(n_pages, n_chunks), messages=[])
            st.rerun()

    if st.session_state.doc_name:
        n_pages, n_chunks = st.session_state.doc_stats
        with st.container(border=True):
            st.caption("ACTIVE KNOWLEDGE BASE")
            st.markdown(f"**📄 {st.session_state.doc_name}**")
            st.caption(f"🟢 Ready • {n_pages} pages • {n_chunks} chunks")

    st.divider()
    if st.button("🗑️ Clear Conversation", use_container_width=True, disabled=not st.session_state.messages):
        st.session_state.messages = []
        st.rerun()
    st.caption(f"🔒 Local Inference • `{config.LLM_MODEL}`")


# ---------- main interface ----------
st.markdown("## Adaptive Knowledge Retrieval Assistant")
st.caption("Grounded document question-answering powered by local semantic search.")
st.divider()

if st.session_state.store is None:
    with st.container(border=True):
        st.markdown("#### Getting Started")
        st.markdown(
            "1. Upload a **.pdf** file in the left sidebar.\n"
            "2. Click **Process & Index PDF** to build the local vector index.\n"
            "3. Ask questions below to get grounded answers with page citations."
        )
elif not st.session_state.messages:
    st.info(f"**{st.session_state.doc_name}** is indexed and ready. Ask any question below.")

for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"], avatar="🧑‍💻" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])

        if msg["role"] == "assistant":
            if msg["sources"]:
                pages = ", ".join(f"Page {p}" for p in sorted({s["page"] for s in msg["sources"]}))
                st.caption(f"📖 **Sources:** {pages}")
                with st.expander("View Source Excerpts"):
                    for idx, s in enumerate(msg["sources"], start=1):
                        st.markdown(f"**Excerpt {idx} — Page {s['page']}**")
                        st.caption(s["text"])

            if msg.get("rating") is None:
                c1, c2, _ = st.columns([1, 1, 12])
                c1.button("👍", key=f"up_{i}", on_click=rate, args=(i, 1))
                c2.button("👎", key=f"down_{i}", on_click=rate, args=(i, -1))
            else:
                st.caption("✓ Feedback recorded")

# ---------- handle new question ----------
ready = st.session_state.store is not None
question = st.chat_input(
    f"Ask a question about {st.session_state.doc_name}..." if ready else "Upload and index a PDF first...",
    disabled=not ready,
)

if question:
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Analyzing document..."):
            results, best_score = retrieve(question, st.session_state.store, history)
            if best_score < config.SIMILARITY_THRESHOLD:
                answer, sources = config.NOT_FOUND_MESSAGE, []
            else:
                try:
                    answer = generate_answer(question, results, history)
                except Exception as e:
                    st.error(f"Ollama error (ensure `{config.LLM_MODEL}` is running): {e}")
                    st.stop()
                sources = [] if answer == config.NOT_FOUND_MESSAGE else results

    st.session_state.messages.extend([
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer, "question": question, "sources": sources, "score": best_score, "rating": None},
    ])
    st.rerun()