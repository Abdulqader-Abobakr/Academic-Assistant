from google import genai
from google.genai import types
from app.core.config import settings


class GeminiClient:
    def __init__(self, api_key: str | None = None):
        key = api_key if api_key is not None else settings.gemini_api_key
        self.key = key
        self.client = genai.Client(api_key=key) if key else None

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not self.client:
            raise RuntimeError('Gemini API key is not configured')
        response = self.client.models.embed_content(model=settings.gemini_embedding_model, contents=texts)
        return [item.values for item in response.embeddings]

    def generate(self, prompt: str) -> str:
        if not self.client:
            raise RuntimeError('Gemini API key is not configured')
        response = self.client.models.generate_content(
            model=settings.gemini_generation_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.1),
        )
        return response.text or ''
