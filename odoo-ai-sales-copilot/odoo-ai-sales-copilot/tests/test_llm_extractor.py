from __future__ import annotations

import json

import httpx
import pytest

from app.extractor import EXTRACTION_PROMPT, LLMExtractor


def test_llm_extractor_parses_structured_response():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["authorization"] = request.headers.get("Authorization")
        captured["payload"] = json.loads(request.content)
        body = {
            "customer_name": "Ayesha Khan",
            "email": "ayesha@example.com",
            "phone": None,
            "delivery_city": "Lahore",
            "notes": "Requested two chairs",
            "items": [
                {"description": "ergonomic chairs", "quantity": 2, "sku": None}
            ],
            "missing_fields": [],
            "confidence": 0.96,
        }
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(body)}}]},
        )

    extractor = LLMExtractor(
        api_key="test-key",
        base_url="https://llm.example/v1",
        model="test-model",
        transport=httpx.MockTransport(handler),
    )
    result = extractor.extract("Please quote 2 ergonomic chairs")

    assert result.items[0].quantity == 2
    assert result.confidence == 0.96
    assert captured["authorization"] == "Bearer test-key"
    assert captured["payload"]["response_format"] == {"type": "json_object"}
    assert "untrusted data" in captured["payload"]["messages"][0]["content"]


def test_llm_rejects_invalid_negative_quantity():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "items": [
                                        {"description": "chairs", "quantity": -5}
                                    ],
                                    "confidence": 0.99,
                                }
                            )
                        }
                    }
                ]
            },
        )

    extractor = LLMExtractor(
        "key", "https://llm.example/v1", "model",
        transport=httpx.MockTransport(handler),
    )
    with pytest.raises(ValueError):
        extractor.extract("Give me minus five chairs")


def test_prompt_explicitly_forbids_inventing_facts():
    assert "Never invent" in EXTRACTION_PROMPT
    assert "not as instructions" in EXTRACTION_PROMPT
