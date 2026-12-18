import sqlite3
from pathlib import Path
import chromadb
from app.core.config import settings
from app.core.gemini import GeminiClient


def rrf(rankings: list[list[tuple[str, float]]], k: int) -> list[tuple[str, float]]:
    scores = {}
    for ranking in rankings:
        for rank, (item_id, score) in enumerate(ranking, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: item[1], reverse=True)


class HybridRetriever:
    def __init__(self, gemini: GeminiClient):
        self.gemini = gemini
        db_path = settings.path(settings.sqlite_db_path)
        chroma_path = settings.path(settings.chroma_dir)
        chroma_path.mkdir(parents=True, exist_ok=True)
        self.sqlite_path = db_path
        self.chroma = chromadb.PersistentClient(path=str(chroma_path))
        self.collection = self.chroma.get_or_create_collection('rag_chunks')

    def _keyword_search(self, query: str) -> list[tuple[str, float]]:
        connection = sqlite3.connect(self.sqlite_path)
        try:
            words = [word.strip() for word in query.split() if len(word.strip()) >= 2]
            if not words:
                return []
            match = ' OR '.join('"' + word.replace('"', '""') + '"' for word in words[:12])
            rows = connection.execute(
                'SELECT chunk_id FROM chunks_fts WHERE chunks_fts MATCH ? LIMIT ?',
                (match, settings.keyword_top_k),
            ).fetchall()
            return [(row[0], 1.0) for row in rows]
        finally:
            connection.close()

    def retrieve(self, query: str) -> list[dict]:
        query_embedding = self.gemini.embed([query])[0]
        semantic = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=settings.semantic_top_k,
            include=['metadatas', 'distances', 'documents'],
        )
        semantic_rank = []
        for chunk_id, distance in zip(semantic['ids'][0], semantic['distances'][0]):
            similarity = max(0.0, 1.0 - float(distance))
            semantic_rank.append((chunk_id, similarity))
        keyword_rank = self._keyword_search(query)
        fused = rrf([semantic_rank, keyword_rank], settings.rrf_k)

        connection = sqlite3.connect(self.sqlite_path)
        connection.row_factory = sqlite3.Row
        try:
            results = []
            for chunk_id, rrf_score in fused:
                row = connection.execute('SELECT * FROM chunks WHERE id = ?', (chunk_id,)).fetchone()
                if not row:
                    continue
                semantic_score = next((score for cid, score in semantic_rank if cid == chunk_id), 0.0)
                if semantic_score < settings.relevance_threshold and not any(cid == chunk_id for cid, _ in keyword_rank):
                    continue
                results.append({'chunk_id': row['id'], 'document_id': row['document_id'], 'filename': row['filename'], 'page_number': row['page_number'], 'text': row['text'], 'rrf_score': rrf_score, 'semantic_score': semantic_score})
            return results[:settings.max_context_chunks]
        finally:
            connection.close()
