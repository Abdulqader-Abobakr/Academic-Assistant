from app.documents.processing import normalize_arabic, create_chunks


def test_normalize_arabic_preserves_meaning():
    text = '  الأستاذُ\tقرأَ   الدّرسَ فيىَ  '
    normalized = normalize_arabic(text)
    assert 'فيىَ' not in normalized
    assert normalized == 'الاستاذ قرا الدرس فيي'


def test_chunks_preserve_page_metadata_and_overlap():
    chunks = create_chunks([{'page_number': 12, 'text': 'أ' * 950}], 'doc-1', 'دليل.pdf', 900, 150)
    assert len(chunks) == 2
    assert all(chunk['page_number'] == 12 for chunk in chunks)
    assert all(chunk['document_id'] == 'doc-1' for chunk in chunks)
    assert all(chunk['filename'] == 'دليل.pdf' for chunk in chunks)
