import httpx
import pytest

from app.services.agent import AgentServiceError, OllamaProvider


OLLAMA_URL = "http://ollama.test:11434"


def _response(content: bytes) -> httpx.Response:
    return httpx.Response(
        status_code=200,
        content=content,
        request=httpx.Request("POST", f"{OLLAMA_URL}/api/chat"),
    )


def test_generate_reply_sends_expected_request(monkeypatch):
    requests = []

    def fake_post(url, *, json, timeout):
        requests.append((url, json, timeout))
        return _response(b'{"message":{"content":"Synthetic reply"}}')

    monkeypatch.setattr("app.services.agent.httpx.post", fake_post)
    provider = OllamaProvider(
        base_url=OLLAMA_URL,
        default_model="qwen3:8b",
    )

    result = provider.generate_reply(
        message="Current question",
        history=[
            {"sender_type": "customer", "content": "Earlier question"},
            {"sender_type": "agent", "content": "Earlier answer"},
        ],
        system_prompt="Synthetic system prompt",
        temperature=0.25,
        max_tokens=64,
    )

    assert result == "Synthetic reply"
    assert requests == [
        (
            f"{OLLAMA_URL}/api/chat",
            {
                "model": "qwen3:8b",
                "messages": [
                    {"role": "system", "content": "Synthetic system prompt"},
                    {"role": "user", "content": "Earlier question"},
                    {"role": "assistant", "content": "Earlier answer"},
                    {"role": "user", "content": "Current question"},
                ],
                "stream": False,
                "options": {"temperature": 0.25, "num_predict": 64},
            },
            120,
        )
    ]


@pytest.mark.parametrize(
    "exception",
    [
        httpx.TimeoutException("synthetic timeout"),
        httpx.ConnectError("synthetic connection failure"),
    ],
)
def test_generate_reply_translates_http_failures(monkeypatch, exception):
    def fake_post(*args, **kwargs):
        raise exception

    monkeypatch.setattr("app.services.agent.httpx.post", fake_post)
    provider = OllamaProvider(base_url=OLLAMA_URL, default_model="qwen3:8b")

    with pytest.raises(AgentServiceError, match="^Ollama request failed$"):
        provider.generate_reply("Synthetic question", [])


def test_generate_reply_translates_http_status_failure(monkeypatch):
    def fake_post(url, **kwargs):
        return httpx.Response(
            status_code=503,
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr("app.services.agent.httpx.post", fake_post)
    provider = OllamaProvider(base_url=OLLAMA_URL, default_model="qwen3:8b")

    with pytest.raises(AgentServiceError, match="^Ollama request failed$"):
        provider.generate_reply("Synthetic question", [])


@pytest.mark.parametrize(
    "body",
    [
        b"not-json",
        b'{"unexpected":"shape"}',
        b'{"message":{}}',
        b'{"message":{"content":7}}',
    ],
)
def test_generate_reply_rejects_invalid_responses(monkeypatch, body):
    monkeypatch.setattr(
        "app.services.agent.httpx.post",
        lambda url, **kwargs: _response(body),
    )
    provider = OllamaProvider(base_url=OLLAMA_URL, default_model="qwen3:8b")

    with pytest.raises(AgentServiceError, match="^Invalid Ollama response$"):
        provider.generate_reply("Synthetic question", [])


def test_generate_reply_does_not_hide_unexpected_programming_errors(monkeypatch):
    def fake_post(*args, **kwargs):
        raise RuntimeError("synthetic programming error")

    monkeypatch.setattr("app.services.agent.httpx.post", fake_post)
    provider = OllamaProvider(base_url=OLLAMA_URL, default_model="qwen3:8b")

    with pytest.raises(RuntimeError, match="^synthetic programming error$"):
        provider.generate_reply("Synthetic question", [])