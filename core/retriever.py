import config
from core.embedder import embed_texts


FOLLOWUP_MARKERS = {"it", "this", "that", "these", "those", "they", "them", "why", "how", "more", "elaborate", "explain", "example", "above"}

def build_search_query(question, history):
    if not history:
        return question

    words = {w.strip("?.,!").lower() for w in question.split()}
    is_short = len(words) < 6
    has_pronoun_or_marker = bool(words & FOLLOWUP_MARKERS)

    if is_short or has_pronoun_or_marker:
        # Find the most recent substantive user question (>= 5 words) so we don't chain "why?" + "explain more"
        user_msgs = [m["content"] for m in history if m["role"] == "user"]
        anchor = next((q for q in reversed(user_msgs) if len(q.split()) >= 5), user_msgs[-1] if user_msgs else "")
        if anchor:
            return f"{anchor} {question}"

    return question


def retrieve(question, store, history=None):
    """Return (top_chunks, best_score)."""
    query = build_search_query(question, history or [])
    query_vector = embed_texts([query], is_query=True)[0]
    results = store.search(query_vector, config.TOP_K)
    best_score = results[0]["score"] if results else 0.0
    return results, best_score
