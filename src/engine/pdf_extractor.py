"""Extract text and tables from PDF using pdfplumber"""

import io
import pdfplumber
from typing import Tuple


def extract_text(file_bytes: bytes) -> Tuple[str, int]:
    pages = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        num_pages = len(pdf.pages)
        for page in pdf.pages:
            text = page.extract_text() or ""
            for table in page.extract_tables():
                for row in table:
                    if row:
                        text += "\n" + " | ".join(str(c).strip() for c in row if c)
            pages.append(text)
    return "\n\n".join(pages), num_pages
