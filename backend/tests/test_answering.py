from app.answering.service import validate_citations, AnsweringService, conversation_only_answer

EVIDENCE = [{'chunk_id': '1', 'document_id': 'doc-1', 'filename': 'دليل.pdf', 'page_number': 12, 'text': 'مدة الدراسة أربع سنوات.', 'rrf_score': 0.4, 'semantic_score': 0.8}]


def test_validates_citation_against_retrieved_chunk():
    answer = {'answer': 'مدة الدراسة أربع سنوات.', 'citations': [{'document_id': 'doc-1', 'filename': 'دليل.pdf', 'page_number': 12, 'excerpt': 'مدة الدراسة أربع سنوات.'}]}
    assert validate_citations(answer, EVIDENCE)


def test_rejects_fabricated_citation():
    answer = {'answer': 'مدة الدراسة خمس سنوات.', 'citations': [{'document_id': 'other', 'filename': 'آخر.pdf', 'page_number': 99, 'excerpt': 'خمس سنوات'}]}
    assert not validate_citations(answer, EVIDENCE)


def test_greeting_is_answered_without_document_evidence():
    result = conversation_only_answer('السلام عليكم')
    assert result is not None
    assert 'أهلاً' in result['answer']
    assert result['citations'] == []


def test_service_without_evidence_returns_insufficient_text():
    class DummyGemini:
        def generate(self, prompt):
            return '{}'

    result = AnsweringService(DummyGemini()).answer('كم مدة الدراسة؟', [])
    assert result['citations'] == []
    assert 'لا أملك معلومات كافية' in result['answer']
