"""
pdf_reader.py
-------------
Handles PDF text extraction using PyMuPDF (fitz).
"""

import fitz  # PyMuPDF


def extract_text_from_pdf(pdf_path: str) -> list:
    """
    Extract text from each page of a PDF file.

    Args:
        pdf_path (str): Absolute path to the PDF file.

    Returns:
        list[str]: A list where each element is the raw text of one page.

    Raises:
        FileNotFoundError: If the PDF path does not exist.
        ValueError: If the PDF has no extractable text.
    """
    doc = fitz.open(pdf_path)

    if doc.page_count == 0:
        raise ValueError("The PDF file appears to be empty.")

    pages_text = []
    for page_num in range(doc.page_count):
        page = doc.load_page(page_num)
        text = page.get_text("text")
        if text.strip():  # Only add pages that have content
            pages_text.append(text)

    doc.close()

    if not pages_text:
        raise ValueError(
            "No extractable text found. The PDF may be scanned or image-based."
        )

    return pages_text


def get_pdf_metadata(pdf_path: str) -> dict:
    """
    Extract basic metadata from a PDF file.

    Args:
        pdf_path (str): Absolute path to the PDF file.

    Returns:
        dict: Dictionary containing page_count and title (if available).
    """
    doc = fitz.open(pdf_path)
    metadata = {
        "page_count": doc.page_count,
        "title": doc.metadata.get("title", "Unknown"),
        "author": doc.metadata.get("author", "Unknown"),
    }
    doc.close()
    return metadata
