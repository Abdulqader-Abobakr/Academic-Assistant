
from contextlib import asynccontextmanager
import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.gemini import GeminiClient
from app.database.session import init_db, SessionLocal
from app.database.models import DocumentRecord
from app.api.schemas import ChatRequest, ChatResponse, HealthResponse
from app.retrieval.hybrid import HybridRetriever
from app.answering.service import (
    AnsweringService,
    conversation_only_answer,
)


def count_documents() -> int:
    session = SessionLocal()
    try:
        return session.query(DocumentRecord).count()
    finally:
        session.close()


gemini = GeminiClient()
retriever = None
answering = AnsweringService(gemini)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()

    connection = sqlite3.connect(
        settings.path(settings.sqlite_db_path)
    )

    try:
        connection.execute(
            'CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts '
            'USING fts5(chunk_id UNINDEXED, text)'
        )
    finally:
        connection.close()

    global retriever
    retriever = HybridRetriever(gemini)

    yield


app = FastAPI(
    title='Simple Arabic Document RAG',
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_methods=['GET', 'POST'],
    allow_headers=['*'],
)


@app.get('/health', response_model=HealthResponse)
def health():
    return {
        'status': (
            'ok'
            if settings.gemini_api_key
            else 'configuration_required'
        ),
        'documents_indexed': count_documents(),
        'gemini_configured': bool(settings.gemini_api_key),
    }


@app.post('/api/chat', response_model=ChatResponse)
def chat(request: ChatRequest):

    if not settings.gemini_api_key:
        raise HTTPException(
            status_code=503,
            detail='Gemini API key is not configured',
        )

    social_answer = conversation_only_answer(request.question)

    if social_answer:
        return social_answer

    if retriever is None:
        raise HTTPException(
            status_code=503,
            detail='The system is not initialized',
        )

    history = [
        message.model_dump()
        for message in request.history
    ]

    # Step 1: Understand the current question using conversation context.
    try:
        resolution = answering.resolve_question(
            request.question,
            history,
        )
    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail='خدمة فهم سياق المحادثة غير مهيأة حاليًا',
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail='تعذر فهم سياق السؤال حاليًا',
        )

    # Step 2: Ask for clarification when the context is ambiguous.
    clarification = resolution.get('clarification')

    if clarification:
        return {
            'answer': clarification,
            'citations': [],
        }

    retrieval_question = (
        resolution.get('query') or request.question
    )

    # Step 3: Retrieve evidence using the resolved question.
    try:
        evidence = retriever.retrieve(retrieval_question)
    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail='خدمة الاسترجاع غير مهيأة حاليًا',
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail='تعذر استرجاع الإجابة حاليًا',
        )

    # Step 4: Generate a grounded answer.
    try:
        return answering.answer(
            question=request.question,
            evidence=evidence,
            history=history,
            retrieval_question=retrieval_question,
        )
    except RuntimeError:
        raise HTTPException(
            status_code=503,
            detail='خدمة التوليد غير مهيأة حاليًا',
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail='تعذر توليد الإجابة حاليًا',
        )
