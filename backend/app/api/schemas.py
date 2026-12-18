
from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=12)


class Citation(BaseModel):
    filename: str
    page_number: int
    excerpt: str | None = None


class ChatResponse(BaseModel):
    answer: str
   


class HealthResponse(BaseModel):
    status: str
    documents_indexed: int
    gemini_configured: bool
