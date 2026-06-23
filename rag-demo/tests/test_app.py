from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    ready_response = client.get("/ready")
    assert ready_response.status_code == 200
    assert ready_response.json() == {"status": "ready"}


def test_ingest_and_ask() -> None:
    ingest_response = client.post("/ingest")
    assert ingest_response.status_code == 200
    payload = ingest_response.json()
    assert payload["documents"] >= 2
    assert payload["chunks"] >= 2

    answer_response = client.post("/ask", json={"question": "防汛期间发现管涌多久内上报？", "top_k": 2})
    assert answer_response.status_code == 200
    answer_payload = answer_response.json()
    assert "30 分钟" in answer_payload["answer"]
    assert len(answer_payload["matches"]) >= 1

    stats_response = client.get("/stats")
    assert stats_response.status_code == 200
    assert stats_response.json()["documents"] >= 3


def test_generate_document() -> None:
    client.post("/ingest")
    response = client.post("/generate", json={"topic": "防汛简报", "document_type": "briefing", "top_k": 3})
    assert response.status_code == 200
    payload = response.json()
    assert payload["title"] == "防汛简报"
    assert len(payload["sections"]) >= 3
    assert len(payload["references"]) >= 1


def test_evaluate() -> None:
    client.post("/ingest")
    response = client.post(
        "/evaluate",
        json=[
            {
                "question": "水利监测周报需要包含哪些结构？",
                "expected_keywords": ["周报", "风险研判"],
            }
        ],
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload[0]["passed"] is True
