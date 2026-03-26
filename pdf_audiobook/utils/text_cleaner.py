"""
text_cleaner.py
---------------
Handles text preprocessing before passing to TTS engine.
Removes noise, normalizes whitespace, and splits text into
manageable chunks to prevent crashes on large PDFs.
"""

import re


# Maximum characters per chunk to avoid TTS engine overload
CHUNK_SIZE = 800


def clean_text(raw_text: str) -> str:
    """
    Clean and normalize raw text extracted from a PDF.

    Steps:
        - Remove excessive whitespace and blank lines.
        - Remove special characters that TTS can't pronounce meaningfully.
        - Normalize multiple spaces into a single space.

    Args:
        raw_text (str): Raw text from PDF extraction.

    Returns:
        str: Cleaned and normalized text string.
    """
    # Replace common ligatures and non-standard characters
    text = raw_text.replace("\ufb01", "fi").replace("\ufb02", "fl")

    # Remove lines with only non-alphabetic characters (page numbers, dividers)
    lines = text.splitlines()
    filtered_lines = []
    for line in lines:
        stripped = line.strip()
        # Keep line only if it contains at least one alphabetic character
        if any(c.isalpha() for c in stripped):
            filtered_lines.append(stripped)

    text = " ".join(filtered_lines)

    # Collapse multiple spaces into one
    text = re.sub(r"\s+", " ", text)

    # Remove characters that are meaningless in speech
    text = re.sub(r"[^\w\s\.,;:!?\-\'\"()]", " ", text)

    # Final strip
    text = text.strip()

    return text


def combine_pages(pages_text: list) -> str:
    """
    Join a list of page strings into a single text block.

    Args:
        pages_text (list[str]): List of per-page text strings.

    Returns:
        str: Single combined string of all pages.
    """
    return " ".join(page for page in pages_text if page.strip())


def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE) -> list:
    """
    Split a large text string into smaller sentence-aware chunks.

    Tries to split at sentence boundaries (periods, exclamation marks,
    question marks) to produce more natural-sounding audio segments.

    Args:
        text (str): Full cleaned text.
        chunk_size (int): Maximum characters per chunk.

    Returns:
        list[str]: List of text chunks.
    """
    if not text:
        return []

    # Split on sentence-ending punctuation followed by a space
    sentences = re.split(r"(?<=[.!?])\s+", text)

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        # If adding this sentence exceeds the limit, save current chunk
        if len(current_chunk) + len(sentence) + 1 > chunk_size:
            if current_chunk.strip():
                chunks.append(current_chunk.strip())
            # If single sentence is longer than chunk_size, force-split it
            if len(sentence) > chunk_size:
                for i in range(0, len(sentence), chunk_size):
                    chunks.append(sentence[i:i + chunk_size].strip())
                current_chunk = ""
            else:
                current_chunk = sentence
        else:
            current_chunk = (current_chunk + " " + sentence).strip()

    # Add any remaining text
    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
