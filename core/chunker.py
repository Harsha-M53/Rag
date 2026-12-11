import config


def split_text(text, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    text = " ".join(text.split())
    if not text:
        return []

    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = min(start + size, length)

        if end < length:
            # 1. Prefer breaking at a sentence boundary (. ? !) in the second half of the window
            half = start + (size // 2)
            best_break = -1
            for sep in (". ", "? ", "! "):
                pos = text.rfind(sep, half, end)
                if pos > best_break:
                    best_break = pos

            if best_break != -1:
                end = best_break + 1
            else:
                # 2. Fallback to nearest word boundary so words aren't cut in half
                space = text.rfind(" ", half, end)
                if space != -1:
                    end = space

        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= length:
            break

        # Ensure forward progress even on abnormally long strings without spaces
        start = max(start + 1, end - overlap)

    return chunks


def split_pages(pages, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    chunks = []
    carry_over = ""

    for page_number, text in pages:
        clean_page = " ".join(text.split())
        if not clean_page:
            continue

        # Prepend tail from previous page so split sentences stay connected
        combined_text = f"{carry_over} {clean_page}".strip() if carry_over else clean_page

        for piece in split_text(combined_text, size=size, overlap=overlap):
            chunks.append({
                "text": piece,
                "page": page_number
            })

        # Save the last `overlap` characters at a clean word boundary for the next page
        if len(clean_page) > overlap:
            tail = clean_page[-overlap:]
            first_space = tail.find(" ")
            carry_over = tail[first_space + 1:] if first_space != -1 else tail
        else:
            carry_over = clean_page

    return chunks