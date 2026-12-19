import pytest


@pytest.mark.parametrize(
    "params, ids, total, page, size, pages, previous, following",
    [
        ({}, range(1, 21), 21, 1, 20, 2, False, True),
        ({"page": 2}, [21], 21, 2, 20, 2, True, False),
        ({"page": 3}, [], 21, 3, 20, 2, True, False),
        ({"page_size": 1, "page": 2}, [2], 21, 2, 1, 21, True, True),
        ({"page_size": 100}, range(1, 22), 21, 1, 100, 1, False, False),
        ({"page_size": 7, "page": 3}, range(15, 22), 21, 3, 7, 3, True, False),
        ({"search": "x" * 100}, [], 0, 1, 20, 0, False, False),
        ({"status": "OFFERED", "page": 2}, [], 0, 2, 20, 0, False, False),
        ({"search": "  ROLE 1 ", "page_size": 3, "page": 2, "sort_order": "desc"},
         [16, 15, 14], 11, 2, 3, 4, True, True),
    ],
)
def test_application_pages(client, application_data, params, ids, total, page,
                           size, pages, previous, following):
    for i in range(1, 22):
        payload = {**application_data, "job_title": f"Role {i}"}
        assert client.post("/applications", json=payload).status_code == 201

    response = client.get("/applications", params=params)
    assert response.status_code == 200
    body = response.json()
    assert [item["id"] for item in body.pop("items")] == list(ids)
    assert body == {
        "total": total, "page": page, "page_size": size, "total_pages": pages,
        "has_previous": previous, "has_next": following,
    }


@pytest.mark.parametrize("params", [
    {"page": 0}, {"page": -1}, {"page": "1.5"},
    {"page_size": 0}, {"page_size": -1}, {"page_size": 101}, {"page_size": "all"},
    {"status": "applied"}, {"status": "UNKNOWN"},
    {"company_id": 0}, {"company_id": -1}, {"company_id": "abc"},
    {"applied_from": "2025-02-29"}, {"applied_to": "yesterday"},
    {"applied_from": "2025-01-02", "applied_to": "2025-01-01"},
    {"search": ""}, {"search": "   "}, {"search": "a" * 101},
    {"sort_by": "company_name"}, {"sort_by": "id desc"},
    {"sort_order": "ascending"}, {"sort_order": "DESC"},
])
def test_invalid_list_query(client, params):
    response = client.get("/applications", params=params)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][0] == "query"
