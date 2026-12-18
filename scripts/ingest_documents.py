import argparse
import sqlite3
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))

import chromadb
from app.core.config import settings
from app.core.gemini import GeminiClient
from app.database.models import ChunkRecord, DocumentRecord
from app.database.session import SessionLocal, init_db
from app.documents.processing import create_chunks, extract_pdf_pages, sha256_file


def process_all(rebuild: bool = False):
    if not settings.gemini_api_key:
        print('خطأ: لم يتم ضبط GEMINI_API_KEY في ملف .env', file=sys.stderr)
        return 2
    init_db()
    documents_dir = settings.path(settings.documents_dir)
    pdfs = sorted(documents_dir.glob('*.pdf'))
    if not pdfs:
        print('لا توجد ملفات PDF في مجلد documents/. أضف المستندات ثم أعد تشغيل أمر الفهرسة.')
        return 1

    gemini = GeminiClient()
    chroma_path = settings.path(settings.chroma_dir)
    chroma_path.mkdir(parents=True, exist_ok=True)
    chroma = chromadb.PersistentClient(path=str(chroma_path))
    collection = chroma.get_or_create_collection('rag_chunks')
    db_path = settings.path(settings.sqlite_db_path)
    session = SessionLocal()

    try:
        existing = {row.filename: row for row in session.query(DocumentRecord).all()}
        if rebuild:
            try:
                chroma.delete_collection('rag_chunks')
            except Exception:
                pass
            collection = chroma.get_or_create_collection('rag_chunks')
            session.query(ChunkRecord).delete()
            session.query(DocumentRecord).delete()
            session.commit()
            existing = {}

        processed = 0
        for pdf in pdfs:
            try:
                file_hash = sha256_file(pdf)
                old = existing.get(pdf.name)
                if old and old.sha256 == file_hash and not rebuild:
                    print(f'تم التخطي بدون تغيير: {pdf.name}')
                    continue

                document_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f'{pdf.name}:{file_hash}'))
                pages = extract_pdf_pages(pdf, settings.ocr_language, settings.ocr_dpi)
                chunks = create_chunks(pages, document_id, pdf.name, settings.chunk_size, settings.chunk_overlap)
                if not chunks:
                    raise RuntimeError('لم يتم استخراج نص قابل للفهرسة من المستند')

                embeddings = gemini.embed([chunk['text'] for chunk in chunks])

                if old:
                    collection.delete(where={'document_id': old.id})
                    session.query(ChunkRecord).where(ChunkRecord.document_id == old.id).delete(synchronize_session=False)
                    session.query(DocumentRecord).where(DocumentRecord.id == old.id).delete(synchronize_session=False)

                collection.upsert(
                    ids=[chunk['id'] for chunk in chunks],
                    embeddings=embeddings,
                    documents=[chunk['text'] for chunk in chunks],
                    metadatas=[{'document_id': document_id, 'filename': pdf.name, 'page_number': chunk['page_number']} for chunk in chunks],
                )
                session.add(DocumentRecord(id=document_id, filename=pdf.name, sha256=file_hash, chunk_count=len(chunks)))
                for chunk in chunks:
                    session.add(ChunkRecord(id=chunk['id'], document_id=document_id, filename=pdf.name, page_number=chunk['page_number'], text=chunk['text']))
                session.commit()
                processed += 1
                print(f'تمت الفهرسة: {pdf.name} ({len(chunks)} جزء)')
            except Exception as error:
                session.rollback()
                print(f'فشل فهرسة {pdf.name}: {error}', file=sys.stderr)

        current_names = {pdf.name for pdf in pdfs}
        for filename, record in list(existing.items()):
            if filename not in current_names:
                collection.delete(where={'document_id': record.id})
                session.query(ChunkRecord).where(ChunkRecord.document_id == record.id).delete(synchronize_session=False)
                session.query(DocumentRecord).where(DocumentRecord.id == record.id).delete(synchronize_session=False)
                session.commit()
                print(f'تم حذف المستند المحذوف من الفهرس: {filename}')

        connection = sqlite3.connect(db_path)
        connection.execute('CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(chunk_id UNINDEXED, text)')
        connection.execute('DELETE FROM chunks_fts')
        rows = session.query(ChunkRecord.id, ChunkRecord.text).all()
        connection.executemany('INSERT INTO chunks_fts(chunk_id, text) VALUES (?, ?)', rows)
        connection.commit()
        connection.close()
        print(f'اكتملت العملية. تمت معالجة {processed} ملفاً جديداً أو متغيراً.')
        return 0
    finally:
        session.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='فهرسة PDFs المحددة للنظام')
    parser.add_argument('--rebuild', action='store_true', help='إعادة بناء جميع الفهارس')
    args = parser.parse_args()
    raise SystemExit(process_all(args.rebuild))
