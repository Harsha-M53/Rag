import ollama

import config

SYSTEM_PROMPT = """You are a question-answering assistant for one PDF document.
Rules:
1. Answer ONLY from the CONTEXT provided in the user message. Never use outside knowledge.
2. If the CONTEXT does not contain the answer, reply with exactly: NOT_FOUND
3. Be accurate and concise. Do not mention the word "context" in your answer.
4. Use the earlier chat only to understand follow-up questions."""


def build_messages(question, chunks, history):
    context = "\n\n".join(f"[Page {c['page']}]\n{c['text']}" for c in chunks)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history[-config.HISTORY_TURNS * 2:]
    messages.append({
        "role": "user",
        "content": f"CONTEXT:\n{context}\n\nQUESTION: {question}",
    })
    return messages


def generate_answer(question, chunks, history):
    """Ask the local LLM. Returns the answer text, or the not-found message."""
    response = ollama.chat(
        model=config.LLM_MODEL,
        messages=build_messages(question, chunks, history),
        options={"temperature": config.TEMPERATURE, "num_ctx": config.NUM_CTX},
    )
    answer = response["message"]["content"].strip()
    if "NOT_FOUND" in answer:
        return config.NOT_FOUND_MESSAGE
    return answer
