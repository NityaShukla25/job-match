import pytest
from pypdf import PdfWriter

from resume import read_resume


def test_pdf_without_text_gives_a_clear_error(tmp_path):
    path = tmp_path / "empty.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(path)
    with pytest.raises(ValueError, match="No text found"):
        read_resume(path)
