import fitz


def load_pdf(path):
    pages = []
    with fitz.open(path) as doc:
        for number, page in enumerate(doc, start=1):
            page_height = page.rect.height
            header_limit = page_height * 0.05
            footer_limit = page_height * 0.95

            # Extract text blocks sorted in natural reading order (top-to-bottom, left-to-right)
            blocks = page.get_text("blocks", sort=True)
            clean_blocks = []

            for b in blocks:
                # b = (x0, y0, x1, y1, "text", block_no, block_type)
                # block_type == 0 ensures we only grab text blocks, not image metadata
                if b[6] == 0:
                    y0, y1, text = b[1], b[3], b[4].strip()
                    if not text:
                        continue
                    # Skip tiny repeating headers/footers in the top/bottom 5% of the page
                    if (y1 <= header_limit or y0 >= footer_limit) and len(text) < 80:
                        continue
                    clean_blocks.append(text)

            page_text = "\n".join(clean_blocks).strip()
            # Fallback to standard extraction if margin filtering was too aggressive
            if not page_text:
                page_text = page.get_text("text", sort=True).strip()

            if page_text:
                pages.append((number, page_text))

    return pages