import fitz  # PyMuPDF
import re
from typing import List, Dict, Any
from config import get_settings

settings = get_settings()


def extract_text_from_pdf(pdf_bytes: bytes) -> List[Dict[str, Any]]:
    """Extract text from PDF bytes, returning list of page texts."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text("text")
        text = clean_text(text)
        if text.strip():
            pages.append({"page": page_num + 1, "text": text})
    doc.close()
    return pages


def clean_text(text: str) -> str:
    """Clean extracted text."""
    # Remove excessive whitespace and normalize newlines
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = text.strip()
    return text


def chunk_text(
    pages: List[Dict[str, Any]],
    chunk_size: int = None,
    chunk_overlap: int = None,
) -> List[Dict[str, Any]]:
    """
    Chunk pages into overlapping text segments with metadata.
    Returns list of {text, page, chunk_index, char_start, char_end}.
    """
    chunk_size = chunk_size or settings.chunk_size
    chunk_overlap = chunk_overlap or settings.chunk_overlap

    chunks = []
    chunk_index = 0

    for page_data in pages:
        text = page_data["text"]
        page_num = page_data["page"]
        start = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            # Try to end at a sentence boundary
            if end < len(text):
                sentence_end = _find_sentence_boundary(text, start, end)
                if sentence_end > start:
                    end = sentence_end

            chunk_text_val = text[start:end].strip()
            if chunk_text_val:
                chunks.append({
                    "text": chunk_text_val,
                    "page": page_num,
                    "chunk_index": chunk_index,
                    "char_start": start,
                    "char_end": end,
                })
                chunk_index += 1

            if end >= len(text):
                break
            # Move forward with overlap
            start = max(start + 1, end - chunk_overlap)

    return chunks


def _find_sentence_boundary(text: str, start: int, end: int) -> int:
    """Find the nearest sentence boundary (. ! ?) before `end`."""
    search_window = text[start:end]
    # Search for last sentence-ending punctuation followed by whitespace
    matches = list(re.finditer(r'[.!?]\s', search_window))
    if matches:
        last = matches[-1]
        return start + last.end()
    # Fallback: newline boundary
    newline_pos = search_window.rfind('\n')
    if newline_pos > 0:
        return start + newline_pos + 1
    return end
