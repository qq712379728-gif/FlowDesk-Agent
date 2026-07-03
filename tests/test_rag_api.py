from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_rag_query_api_known_question() -> None:
    response = client.post(
        "/rag/query",
        json={"query": "VPN 连接不上应该怎么处理？", "top_k": 3},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["query"] == "VPN 连接不上应该怎么处理？"
    assert payload["confidence"] in {"high", "medium"}
    assert payload["route_hint"] == "support_agent"
    assert payload["failure_mode"] is None
    assert payload["citations"]
    assert payload["chunks"]
    assert any(citation["source"] == "vpn.md" for citation in payload["citations"])


def test_rag_query_api_unknown_question() -> None:
    response = client.post(
        "/rag/query",
        json={"query": "帮我预测明天股票涨跌", "top_k": 3},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["confidence"] == "low"
    assert payload["route_hint"] == "unknown"
    assert payload["failure_mode"] == "no_relevant_context"
    assert payload["citations"] == []
    assert payload["chunks"] == []


def test_rag_sources_api() -> None:
    response = client.get("/rag/sources")

    assert response.status_code == 200
    payload = response.json()
    assert [source["source"] for source in payload] == [
        "account_password.md",
        "permission_request.md",
        "software_install.md",
        "vpn.md",
    ]
    assert all(source["path"].endswith(source["source"]) for source in payload)
