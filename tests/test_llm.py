from pktai_tui.services.llm import DEFAULT_MODEL, LLMService


def test_from_env_uses_documented_default_model(monkeypatch):
    monkeypatch.delenv("LLM_MODEL", raising=False)
    monkeypatch.delenv("OLLAMA_MODEL", raising=False)

    service = LLMService.from_env()

    assert service.model == DEFAULT_MODEL
