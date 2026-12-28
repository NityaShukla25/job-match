from pathlib import Path

from pypdf import PdfReader

RESUME = Path(__file__).with_name("resume.pdf")


def read_resume(path=RESUME):
    pages = [page.extract_text() for page in PdfReader(path).pages]
    text = " ".join(" ".join(pages).split())
    if not text:
        raise ValueError("No text found in the resume. Is it a scanned picture?")
    return text
