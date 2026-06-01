from forklift_pm.rag import search_kb


def test_rag_returns_battery_context():
    results = search_kb("battery temperature charger low state of health", kb_dir="knowledge_base", limit=2)
    assert results
    assert any("battery" in item.source for item in results)
