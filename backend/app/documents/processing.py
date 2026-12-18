import hashlib
import re
import uuid
from pathlib import Path
import fitz

ARABIC_DIACRITICS = re.compile(r'[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]')


def normalize_arabic(text: str) -> str:
    text = ARABIC_DIACRITICS.sub('', text)
    text = text.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    text = re.sub(r'[ـ]', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as file:
        for block in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def extract_pdf_pages(path: Path, ocr_language: str = 'ara', dpi: int = 300) -> list[dict]:
    pages = []
    pdf = fitz.open(path)
    for index, page in enumerate(pdf, start=1):
        text = page.get_text('text').strip()
        if len(normalize_arabic(text)) < 40:
            try:
                import pytesseract
                from PIL import Image
                import io
                pix = page.get_pixmap(dpi=dpi)
                image = Image.open(io.BytesIO(pix.tobytes('png')))
                text = pytesseract.image_to_string(image, lang=ocr_language)
            except Exception:
                text = ''
        pages.append({'page_number': index, 'text': normalize_arabic(text)})
    pdf.close()
    return pages


def create_chunks(pages: list[dict], document_id: str, filename: str, chunk_size: int = 900, overlap: int = 150) -> list[dict]:
    chunks = []
    for page in pages:
        text = page['text']
        if not text:
            continue
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunk_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f'{document_id}:{page["page_number"]}:{start}:{chunk_text[:80]}'))
                chunks.append({'id': chunk_id, 'document_id': document_id, 'filename': filename, 'page_number': page['page_number'], 'text': chunk_text})
            if end >= len(text):
                break
            start = max(0, end - overlap)
    return chunks
