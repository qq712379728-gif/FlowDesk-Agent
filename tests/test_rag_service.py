from rag.service import build_rag_service

EXPECTED_RESPONSE_KEYS = {
    "query",
    "answer",
    "confidence",
    "route_hint",
    "failure_mode",
    "citations",
    "chunks",
}


def test_query_known_it_issue_returns_citations() -> None:
    service = build_rag_service("data/knowledge_base")

    response = service.query("VPN 连接不上 账号过期怎么办", top_k=3)

    assert response["query"] == "VPN 连接不上 账号过期怎么办"
    assert response["confidence"] in {"high", "medium"}
    assert response["route_hint"] == "support_agent"
    assert response["failure_mode"] is None
    assert response["citations"]
    assert response["chunks"]
    assert response["citations"][0].keys() >= {"source", "chunk_id", "score", "quote"}
    assert any(citation["source"] == "vpn.md" for citation in response["citations"])


def test_query_unknown_issue_returns_low_confidence() -> None:
    service = build_rag_service("data/knowledge_base")

    response = service.query("帮我预测明天股票涨跌", top_k=3)

    assert response["confidence"] == "low"
    assert "没有找到足够相关" in response["answer"]
    assert response["route_hint"] == "unknown"
    assert response["failure_mode"] == "no_relevant_context"
    assert response["citations"] == []
    assert response["chunks"] == []


def test_list_sources_returns_kb_files() -> None:
    service = build_rag_service("data/knowledge_base")

    sources = service.list_sources()

    assert [source["source"] for source in sources] == [
        "account_password.md",
        "permission_request.md",
        "software_install.md",
        "vpn.md",
    ]
    assert all(source["path"].endswith(source["source"]) for source in sources)


def test_response_has_stable_keys() -> None:
    service = build_rag_service("data/knowledge_base")

    response = service.query("如何申请管理员权限？", top_k=2)

    assert set(response) == EXPECTED_RESPONSE_KEYS
