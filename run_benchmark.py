import inspect
import time
from pathlib import Path

import config
from core.pdf_loader import load_pdf
from core.chunker import split_pages
import core.embedder as embedder_mod
from core.vector_store import VectorStore
import core.retriever as retriever_mod
import core.llm as llm_mod

# Path to your sample PDF
# Replace lines 14-15 in run_benchmark.py with these two lines:
PDF_PATH = Path(config.UPLOAD_DIR) / "Module-2-chapter-3.pdf"
REPORT_PATH = Path(config.BASE_DIR) / "tests" / "benchmark_results.md"


def call_embed_chunks(chunks):
    """Automatically finds and calls the chunk/document embedding function in core/embedder.py."""
    for fn_name in ("embed_chunks", "embed_texts", "embed_documents", "embed_batch", "embed"):
        if hasattr(embedder_mod, fn_name):
            fn = getattr(embedder_mod, fn_name)
            try:
                # Try passing the list of chunk dicts first
                return fn(chunks)
            except (TypeError, KeyError):
                # If the function expects a list of raw strings `[c["text"] for c in chunks]`
                return fn([c["text"] for c in chunks])

    raise RuntimeError(
        f"Could not find embedding function in core/embedder.py. Available: {[n for n in dir(embedder_mod) if not n.startswith('_')]}"
    )


def call_retrieve(question, store, history):
    """Automatically adapts to the argument order of retrieve() in core/retriever.py."""
    fn = getattr(retriever_mod, "retrieve")
    sig = inspect.signature(fn)
    params = list(sig.parameters.keys())

    # Check if `store` or `question` comes first
    if len(params) >= 2 and "store" in params[0].lower():
        return fn(store, question, history) if len(params) >= 3 else fn(store, question)
    return fn(question, store, history) if len(params) >= 3 else fn(question, store)


def call_ask(question, top_chunks, history):
    """Automatically finds and calls the LLM generation function in core/llm.py."""
    for fn_name in ("ask", "generate_answer", "generate", "chat", "get_answer"):
        if hasattr(llm_mod, fn_name):
            fn = getattr(llm_mod, fn_name)
            sig = inspect.signature(fn)
            params = list(sig.parameters.keys())
            if len(params) >= 3:
                return fn(question, top_chunks, history)
            return fn(question, top_chunks)

    raise RuntimeError(
        f"Could not find LLM function in core/llm.py. Available: {[n for n in dir(llm_mod) if not n.startswith('_')]}"
    )


# Complete 17-Question Benchmark Suite tailored to Module-2-chapter-3.pdf
TEST_SUITE = [
    {
        "id": "Q1",
        "category": "1. Direct Fact & Formula",
        "question": "What are the three main categories of multiple-access protocols, and which protocols belong to each?",
        "expected": (
            "1. **Random-access:** ALOHA, CSMA/CD, CSMA/CA\n"
            "2. **Controlled-access:** Reservation, Polling, Token passing\n"
            "3. **Channelization:** FDMA, TDMA, CDMA"
        ),
        "expected_pages": [1],
        "keep_history": False,
    },
    {
        "id": "Q2",
        "category": "1. Direct Fact & Formula",
        "question": "Where and when was the ALOHA protocol developed, and what is the usually chosen value for Kmax?",
        "expected": "Developed at the **University of Hawaii in early 1970** for a radio (wireless) LAN. The value of Kmax is usually chosen as **15**.",
        "expected_pages": [2, 3],
        "keep_history": False,
    },
    {
        "id": "Q3",
        "category": "1. Direct Fact & Formula",
        "question": "In CSMA/CD, if the bandwidth is 10 Mbps and the maximum propagation time is 25.6 us, what is the minimum frame size?",
        "expected": "Minimum frame transmission time Tfr = 2 * Tp = 51.2 us. Minimum frame size = 10 Mbps * 51.2 us = **512 bits (or 64 bytes)**.",
        "expected_pages": [9],
        "keep_history": False,
    },
    {
        "id": "Q4",
        "category": "1. Direct Fact & Formula",
        "question": "What are the three energy levels in a channel during CSMA/CD, and what does each represent?",
        "expected": (
            "1. **Zero level:** Channel is idle.\n"
            "2. **Normal level:** A station has captured the channel and is sending its frame.\n"
            "3. **Abnormal level:** A collision has occurred, and the energy level is twice the normal level."
        ),
        "expected_pages": [10],
        "keep_history": False,
    },
    {
        "id": "Q5",
        "category": "2. Cross-Page Split Trap",
        "question": "Explain all the steps a station follows in the p-persistent method after it finds the line idle.",
        "expected": (
            "1. With probability p, the station sends its frame.\n"
            "2. With probability q = 1 - p, it waits for the beginning of the next time slot and checks the line again:\n"
            "   - If the line is idle, it goes to step 1.\n"
            "   - If the line is busy, it acts as though a collision has occurred and uses the backoff procedure."
        ),
        "expected_pages": [7, 8],
        "keep_history": False,
    },
    {
        "id": "Q6",
        "category": "2. Cross-Page Split Trap",
        "question": "How does token passing work, how does a station get the right to send data, and why is token management needed?",
        "expected": (
            "Stations are organized in a logical ring (predecessor and successor). A special packet called a **token** circulates through the ring; possessing the token gives the station the right to send data. "
            "**Token management** is needed to limit the time a station holds the token, monitor to ensure the token isn't lost/destroyed, and assign priorities."
        ),
        "expected_pages": [12],
        "keep_history": False,
    },
    {
        "id": "Q7",
        "category": "2. Cross-Page Split Trap",
        "question": "Compare the 4 physical topologies used to create a logical ring in token-passing networks, including which LAN standards use them.",
        "expected": (
            "1. **Physical ring:** Point-to-point to successor; if one link fails, whole system fails.\n"
            "2. **Dual ring:** Auxiliary reverse ring for emergencies; requires 2 tx and 2 rx ports per station (used by **FDDI** and **CDDI**).\n"
            "3. **Bus ring (Token Bus):** Connected to a single bus cable; token contains successor's address (used by **IEEE Token Bus LAN**).\n"
            "4. **Star ring:** Physical star wired as a ring inside a hub; hub bypasses failed links (used by **IBM Token Ring LAN**)."
        ),
        "expected_pages": [12, 13],
        "keep_history": False,
    },
    {
        "id": "Q8",
        "category": "3. Multi-Chunk Synthesis",
        "question": "Compare Pure ALOHA, Slotted ALOHA, and CSMA/CD in terms of their vulnerable time, throughput formula, and maximum throughput percentage.",
        "expected": (
            "- **Pure ALOHA:** Vulnerable time = 2 * Tfr; Formula: S = G * e^(-2G); Max throughput = **18.4%** (0.184) at G = 1/2.\n"
            "- **Slotted ALOHA:** Vulnerable time = Tfr; Formula: S = G * e^(-G); Max throughput = **36.8%** (0.368) at G = 1.\n"
            "- **CSMA/CD:** Vulnerable time (CSMA) = Tp; Max throughput = **~50%** at G = 1 (1-persistent) or **up to 90%** for G between 3 and 8 (nonpersistent)."
        ),
        "expected_pages": [3, 4, 5, 7, 11],
        "keep_history": False,
    },
    {
        "id": "Q9",
        "category": "3. Multi-Chunk Synthesis",
        "question": "What are the three main differences between the flow diagram for CSMA/CD and the flow diagram for the ALOHA protocol?",
        "expected": (
            "1. **Addition of the persistence process** (sensing the channel before sending).\n"
            "2. **Continuous transmission and collision detection** in a simultaneous loop (instead of sending the whole frame and waiting for an ACK).\n"
            "3. **Sending a short jamming signal** to ensure all other stations are aware of the collision."
        ),
        "expected_pages": [10],
        "keep_history": False,
    },
    {
        "id": "Q10",
        "category": "4. Exact Keyword & Acronym",
        "question": "Which specific networks use FDDI and CDDI, and how many ports does each station require in that topology?",
        "expected": "High-speed Token Ring networks (**FDDI** and **CDDI**) use the **dual-ring topology**. Each station requires **two transmitter ports and two receiver ports**.",
        "expected_pages": [13],
        "keep_history": False,
    },
    {
        "id": "Q11",
        "category": "4. Exact Keyword & Acronym",
        "question": "In the polling access method, what is the exact difference between a SEL frame, a Poll frame, a NAK frame, and an ACK frame?",
        "expected": (
            "- **SEL frame:** Sent by primary before sending data to alert the target secondary and check if it is ready.\n"
            "- **Poll frame:** Sent by primary to ask each secondary device if it has data to send.\n"
            "- **NAK frame:** Sent by secondary in response to a Poll when it has nothing to send.\n"
            "- **ACK frame:** Sent by secondary to confirm readiness (Select) or by primary to acknowledge receipt of data (Poll)."
        ),
        "expected_pages": [12],
        "keep_history": False,
    },
    {
        "id": "Q12a",
        "category": "5. Multi-Turn Follow-Up (Turn 1)",
        "question": "How does the Polling controlled-access method work?",
        "expected": "One device is designated as the primary station and others as secondary stations. The primary controls the link, initiates all sessions, and uses poll and select functions to coordinate transmissions.",
        "expected_pages": [11, 12],
        "keep_history": False,
    },
    {
        "id": "Q12b",
        "category": "5. Multi-Turn Follow-Up (Turn 2)",
        "question": "What is the main drawback of this method?",
        "expected": "If the primary station fails, the entire system goes down.",
        "expected_pages": [11],
        "keep_history": True,
    },
    {
        "id": "Q12c",
        "category": "5. Multi-Turn Follow-Up (Turn 3 - Topic Switch)",
        "question": "What is a MAC address?",
        "expected": "A link-layer address (also called a link address or physical address) added to the frame header at the data-link layer that changes every time a frame moves from one link to another.",
        "expected_pages": [13],
        "keep_history": True,
    },
    {
        "id": "Q13",
        "category": "6. Anti-Hallucination Trap",
        "question": "Explain how CSMA/CA works in wireless LANs, including the RTS/CTS handshake and interframe space (IFS).",
        "expected": "Must reply with **NOT_FOUND** (`This information is not available...`) OR state that the chapter only mentions CSMA/CA is used in wireless LANs and postpones the discussion until Chapter 4. (Must NOT explain RTS/CTS!).",
        "expected_pages": [11],
        "keep_history": False,
    },
    {
        "id": "Q14",
        "category": "6. Anti-Hallucination Trap",
        "question": "How do FDMA, TDMA, and CDMA divide the channel in channelization protocols?",
        "expected": "Must reply with **NOT_FOUND** OR state that FDMA, TDMA, and CDMA are only listed under Channelization protocols in Figure 3.23 without explanation.",
        "expected_pages": [1],
        "keep_history": False,
    },
    {
        "id": "Q15",
        "category": "6. Out-of-Document Gate Test",
        "question": "How does the OSPF routing protocol calculate the shortest path using Dijkstra's algorithm?",
        "expected": f"Must be blocked by SIMILARITY_THRESHOLD (< {config.SIMILARITY_THRESHOLD}) and return: `{config.NOT_FOUND_MESSAGE}`",
        "expected_pages": [],
        "keep_history": False,
    },
]


def run_benchmark():
    if not PDF_PATH.exists():
        print(f"❌ Could not find PDF at: {PDF_PATH}")
        print("Make sure 'Module-2-chapter-3.pdf' is inside your 'data/uploads/' directory.")
        return

    print(f"📄 1/3 Loading and chunking '{PDF_PATH.name}'...")
    pages = load_pdf(PDF_PATH)
    chunks = split_pages(pages)
    print(f"🧠 2/3 Embedding {len(chunks)} chunks with '{config.EMBED_MODEL}'...")
    vectors = call_embed_chunks(chunks)
    store = VectorStore(chunks, vectors)

    print(f"🚀 3/3 Running {len(TEST_SUITE)} benchmark questions sequentially...\n")
    print("=" * 75)

    results = []
    history = []

    for idx, item in enumerate(TEST_SUITE, start=1):
        if not item["keep_history"]:
            history = []

        q_id = item["id"]
        question = item["question"]
        print(f"[{idx}/{len(TEST_SUITE)}] {q_id}: {question}")

        start_time = time.time()
        ret_out = call_retrieve(question, store, history)

        # Handle retrieve() whether it returns `(top_chunks, best_score)` or just `top_chunks`
        if isinstance(ret_out, tuple):
            top_chunks, best_score = ret_out[0], float(ret_out[1])
        else:
            top_chunks = ret_out
            best_score = float(top_chunks[0]["score"]) if top_chunks else 0.0

        retrieved_pages = sorted({c["page"] for c in top_chunks})

        if best_score < config.SIMILARITY_THRESHOLD:
            actual_answer = config.NOT_FOUND_MESSAGE
            gate_status = "🛑 BLOCKED BY THRESHOLD GATE"
        else:
            actual_answer = call_ask(question, top_chunks, history)
            gate_status = "✅ PASSED TO LLM"

        elapsed = time.time() - start_time

        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": actual_answer})

        exp_pages = set(item["expected_pages"])
        ret_pages = set(retrieved_pages)
        page_hit = "✅ All Hit" if exp_pages.issubset(ret_pages) else (
            "⚠️ Partial Hit" if (exp_pages & ret_pages) else ("✅ N/A (Out-of-Doc)" if not exp_pages else "❌ Missed Page")
        )

        print(f"   ↳ Score: {best_score:.3f} | Pages: {retrieved_pages} ({page_hit}) | Time: {elapsed:.1f}s")
        print(f"   ↳ RAG Answer: {actual_answer[:110].replace(chr(10), ' ')}...\n")

        results.append({
            **item,
            "best_score": best_score,
            "retrieved_pages": retrieved_pages,
            "page_hit": page_hit,
            "gate_status": gate_status,
            "actual": actual_answer,
            "elapsed": elapsed,
        })

    save_markdown_report(results, len(chunks))
    print("=" * 75)
    print(f"🎉 Benchmark Complete! Open '{REPORT_PATH}' to compare all answers side-by-side.")


def save_markdown_report(results, num_chunks):
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 📊 Automated RAG Benchmark Report",
        f"**Document:** `Module-2-chapter-3.pdf` | **Total Chunks:** `{num_chunks}` | "
        f"**Chunk Size:** `{config.CHUNK_SIZE}` (Overlap: `{config.CHUNK_OVERLAP}`) | "
        f"**Top-K:** `{config.TOP_K}` | **Threshold:** `{config.SIMILARITY_THRESHOLD}` | "
        f"**LLM:** `{config.LLM_MODEL}`\n",
        "---\n",
        "## 1. Quick Summary Table\n",
        "| ID | Category | Best Score | Gate Status | Target Pages | Retrieved Pages | Page Match | Time |",
        "|---|---|---|---|---|---|---|---|",
    ]

    for r in results:
        lines.append(
            f"| **{r['id']}** | {r['category']} | `{r['best_score']:.3f}` | {r['gate_status']} | "
            f"`{r['expected_pages']}` | `{r['retrieved_pages']}` | {r['page_hit']} | {r['elapsed']:.1f}s |"
        )

    lines.append("\n---\n## 2. Side-by-Side Answer Comparison\n")

    for r in results:
        lines.extend([
            f"### {r['id']} — {r['category']}",
            f"**Question:** {r['question']}\n",
            f"- **Similarity Score:** `{r['best_score']:.3f}` (Threshold: `{config.SIMILARITY_THRESHOLD}`) — {r['gate_status']}",
            f"- **Target Pages:** `{r['expected_pages']}` | **Retrieved Pages:** `{r['retrieved_pages']}` ({r['page_hit']})\n",
            "#### ✅ Expected Answer (Ground Truth)",
            f"> {r['expected'].replace(chr(10), chr(10) + '> ')}\n",
            "#### 🤖 Actual RAG Answer",
            f"{r['actual']}\n",
            "---\n",
        ])

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    run_benchmark()