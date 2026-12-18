from app.retrieval.hybrid import rrf


def test_rrf_combines_rankings():
    fused = rrf([[('a', 0.9), ('b', 0.8)], [('b', 1.0), ('c', 0.7)]], k=60)
    assert fused[0][0] == 'b'
    ids = {item[0] for item in fused}
    assert ids == {'a', 'b', 'c'}
