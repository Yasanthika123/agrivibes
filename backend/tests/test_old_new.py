from tests.conftest import upload

OLD = "fertiliser_subsidy_circular_2026.pdf"
CURRENT = "paddy_cultivation_guide.pdf"


def sources(client, **extra):
    body = {"query": "subsidy deadline", "k": 20, **extra}
    return {hit["source"] for hit in client.post("/search", json=body).json()["hits"]}


def test_upload_stores_status_and_date(client, vector_store):
    body = upload(client, OLD, "policy", status="old", effective_from="2025-01-01").json()

    assert body["status"] == "old"
    assert body["effective_from"] == "2025-01-01"
    metadata = [item["metadata"] for item in vector_store.store.values()]
    assert {m["status"] for m in metadata} == {"old"}
    assert {m["effective_from"] for m in metadata} == {"2025-01-01"}


def test_reuploading_with_status_does_not_duplicate(client, vector_store):
    upload(client, OLD, "policy", status="old", effective_from="2025-01-01")
    first = len(vector_store.store)
    upload(client, OLD, "policy", status="old", effective_from="2025-01-01")

    assert len(vector_store.store) == first


def test_search_skips_old_documents_by_default(client):
    upload(client, OLD, "policy", status="old", effective_from="2025-01-01")
    upload(client, CURRENT, "cultivation_guide", status="current", effective_from="2026-01-01")

    assert sources(client) == {CURRENT}


def test_search_includes_old_documents_when_asked(client):
    upload(client, OLD, "policy", status="old", effective_from="2025-01-01")
    upload(client, CURRENT, "cultivation_guide", status="current", effective_from="2026-01-01")

    assert sources(client, include_old=True) == {OLD, CURRENT}