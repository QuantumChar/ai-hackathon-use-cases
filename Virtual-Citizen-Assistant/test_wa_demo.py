import json

from demo import DATA_PATH, search_documents


def test_basic_food_returns_washington_source():
    documents = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    results = search_documents(documents, "Basic Food")
    assert any(item["source_url"].startswith("https://www.dshs.wa.gov/") for item in results)


def test_unknown_and_empty_queries_do_not_invent_results():
    documents = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    assert search_documents(documents, "unrelatedxyz") == []
    assert search_documents(documents, "") == []
