"""Tests del proveedor de LLM compatible OpenAI (Groq) en el Agente Semántico."""
import pytest

from app.core.config import settings
from app.services import ollama_service as om


@pytest.mark.asyncio
async def test_openai_provider_is_used(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(settings, "LLM_API_KEY", "test-key")
    om.ollama_service._down_until = 0.0

    async def _fake(prompt):
        return "Mañana estudiaré en la universidad."
    monkeypatch.setattr(om.ollama_service, "_generate_openai", _fake)

    text, kv = await om.ollama_service.glosses_to_text(
        ["MAÑANA"], entities={"verb": "ESTUDIAR", "place": "UNIVERSIDAD"}
    )
    assert "universidad" in text.lower()
    assert kv is None  # la API OpenAI no maneja KV de Ollama


@pytest.mark.asyncio
async def test_openai_without_key_falls_back(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(settings, "LLM_API_KEY", "")
    om.ollama_service._down_until = 0.0

    text, _ = await om.ollama_service.glosses_to_text(["HOLA"])
    assert text  # cae al fallback gramatical


@pytest.mark.asyncio
async def test_health_openai_requires_key(monkeypatch):
    monkeypatch.setattr(settings, "LLM_PROVIDER", "openai")
    monkeypatch.setattr(settings, "LLM_API_KEY", "abc")
    assert await om.ollama_service.health() is True
    monkeypatch.setattr(settings, "LLM_API_KEY", "")
    assert await om.ollama_service.health() is False
