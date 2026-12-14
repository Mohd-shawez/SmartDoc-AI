import fitz


def extract_pdf_text(pdf_bytes):

    if not pdf_bytes:
        raise ValueError("PDF file is empty.")

    text_parts = []

    with fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    ) as document:

        if document.is_encrypted:
            raise ValueError("PDF is password protected.")

        for page_number, page in enumerate(document, start=1):

            text = page.get_text("text")

            if text.strip():
                text_parts.append(
                    f"\n[Page {page_number}]\n{text}"
                )

    return "\n".join(text_parts).strip()