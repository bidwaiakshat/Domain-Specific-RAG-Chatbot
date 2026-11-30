from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

MAX_MB = 20


def load_pdfs(files):
    pages = []
    errors = []

    for f in files:
        # check file type and size
        if not f.name.lower().endswith(".pdf"):
            errors.append(f.name + " is not a PDF file")
            continue
        if f.size > MAX_MB * 1024 * 1024:
            errors.append(f.name + " is bigger than " + str(MAX_MB) + " MB")
            continue

        # read the pdf
        try:
            reader = PdfReader(f)
            count_before = len(pages)
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():   # skip empty pages
                    pages.append({"text": text, "source": f.name, "page": i + 1})
        except Exception:
            errors.append("Could not read " + f.name)
            continue

        if len(pages) == count_before:
            errors.append("No text found in " + f.name + " (maybe a scanned PDF)")

    return pages, errors


def make_chunks(pages):
    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = []
    for p in pages:
        for piece in splitter.split_text(p["text"]):
            chunks.append({"text": piece, "source": p["source"], "page": p["page"]})
    return chunks