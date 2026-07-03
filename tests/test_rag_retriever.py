from rag.chunker import Chunk, chunk_documents
from rag.loader import load_documents
from rag.retriever import SearchResult, SimpleTfidfRetriever


def _sample_chunks() -> list[Chunk]:
    documents = load_documents("data/knowledge_base")
    return chunk_documents(documents, chunk_size=500, overlap=80)


def test_search_vpn_returns_vpn_source() -> None:
    retriever = SimpleTfidfRetriever(_sample_chunks())

    results = retriever.search("VPN 连接不上 账号过期", top_k=3)

    assert results
    assert isinstance(results[0], SearchResult)
    assert results[0].source == "vpn.md"
    assert results[0].score > 0


def test_search_permission_returns_permission_source() -> None:
    retriever = SimpleTfidfRetriever(_sample_chunks())

    results = retriever.search("临时权限 审批 回收", top_k=3)

    assert results
    assert results[0].source == "permission_request.md"
    assert results[0].score > 0


def test_empty_query_returns_empty_results() -> None:
    retriever = SimpleTfidfRetriever(_sample_chunks())

    assert retriever.search("") == []
    assert retriever.search("   ") == []


def test_top_k_limits_results() -> None:
    chunks = [
        Chunk("a.md::chunk-000", "a.md", "VPN 连接 账号", 0, 9),
        Chunk("b.md::chunk-000", "b.md", "VPN 连接 速度", 0, 9),
        Chunk("c.md::chunk-000", "c.md", "VPN 客户端 版本", 0, 10),
    ]
    retriever = SimpleTfidfRetriever(chunks)

    assert len(retriever.search("VPN 连接", top_k=2)) == 2
    assert retriever.search("VPN 连接", top_k=0) == []
    assert retriever.search("VPN 连接", top_k=-1) == []


def test_scores_are_sorted_descending() -> None:
    chunks = [
        Chunk("a.md::chunk-000", "a.md", "VPN VPN VPN 连接 账号", 0, 15),
        Chunk("b.md::chunk-000", "b.md", "VPN 连接", 0, 6),
        Chunk("c.md::chunk-000", "c.md", "账号 密码", 0, 5),
    ]
    retriever = SimpleTfidfRetriever(chunks)

    scores = [result.score for result in retriever.search("VPN 连接", top_k=3)]

    assert scores == sorted(scores, reverse=True)
