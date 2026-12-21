import fitz


def extract_text_from_pdf(pdf_file):

    document = fitz.open(
        stream=pdf_file,
        filetype="pdf"
    )

    extracted_pages = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text()

        extracted_pages.append({
            "page": page_number,
            "text": text
        })

    document.close()

    return extracted_pages


def create_text_chunks(pages, chunk_size=500):

    chunks = []

    for page in pages:

        words = page["text"].split()

        for i in range(0, len(words), chunk_size):

            chunk_text = " ".join(
                words[i:i + chunk_size]
            )

            chunks.append({
                "page": page["page"],
                "text": chunk_text
            })

    return chunks
