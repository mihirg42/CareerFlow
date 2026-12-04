import pytest

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")


@pytest.fixture
def valid_interview_data(eligible_application, interview_data):
    return {
        **interview_data,
        "application_id": eligible_application["id"],
    }


@pytest.fixture
def created_interview(client, valid_interview_data):
    response = client.post(
        "/interviews",
        json=valid_interview_data,
    )

    assert response.status_code == 201

    return response.json()


def test_get_interviews_empty(client):
    response = client.get("/interviews")

    assert response.status_code == 200
    assert response.json() == []


def test_create_interview(client, valid_interview_data):
    response = client.post(
        "/interviews",
        json=valid_interview_data,
    )

    assert response.status_code == 201

    result = response.json()

    assert result["id"] == 1
    assert result["status"] == "SCHEDULED"
    assert result["application_id"] == (valid_interview_data["application_id"])
    assert result["round_number"] == 1
    assert result["duration_minutes"] == 60
    assert result["interview_type"] == "TECHNICAL"

    assert "created_at" in result
    assert "updated_at" in result

    assert result["created_at"] == result["updated_at"]

    assert datetime.fromisoformat(result["scheduled_at"]).utcoffset() == timedelta(
        hours=5, minutes=30
    )


def test_get_interview(client, created_interview):
    interview_id = created_interview["id"]

    response = client.get(f"/interviews/{interview_id}")

    assert response.status_code == 200
    assert response.json() == created_interview


def test_get_nonexistent_interview(client):
    response = client.get("/interviews/999")

    assert response.status_code == 404
    assert "detail" in response.json()


def test_get_interviews_by_application(client, created_interview, valid_interview_data):
    response = client.post(
        "/interviews",
        json={
            **valid_interview_data,
            "round_number": 2,
        },
    )

    assert response.status_code == 201

    second = response.json()

    app_id = created_interview["application_id"]

    response = client.get(f"/applications/{app_id}/interviews")

    assert response.status_code == 200

    results = response.json()

    assert len(results) == 2
    assert created_interview in results
    assert second in results

    assert all(interview["application_id"] == app_id for interview in results)


def test_get_interviews_nonexistent_application(client):
    response = client.get("/applications/999/interviews")

    assert response.status_code == 404
    assert "detail" in response.json()


def test_create_interview_ineligible_application(
    client,
    created_application,
    interview_data,
):
    response = client.post(
        "/interviews",
        json={
            **interview_data,
            "application_id": created_application["id"],
        },
    )

    assert response.status_code == 409
    assert client.get("/interviews").json() == []


def test_create_duplicate_interview_round(
    client,
    created_interview,
    valid_interview_data,
):
    response = client.post(
        "/interviews",
        json=valid_interview_data,
    )

    assert response.status_code == 409
    assert len(client.get("/interviews").json()) == 1


def test_create_interview_past_schedule(client, valid_interview_data):
    response = client.post(
        "/interviews",
        json={
            **valid_interview_data,
            "scheduled_at": (datetime.now(IST) - timedelta(days=1)).isoformat(),
        },
    )

    assert response.status_code == 422
    assert client.get("/interviews").json() == []


@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("application_id", 0),
        ("round_number", 0),
        ("round_number", -1),
        ("duration_minutes", 0),
        ("duration_minutes", -1),
        ("interview_type", "INVALID"),
        ("meeting_url", "invalid-url"),
        ("scheduled_at", "invalid-date"),
        ("scheduled_at", "2030-01-01T12:00:00"),
    ],
)
def test_create_interview_invalid_fields(
    client,
    valid_interview_data,
    field,
    invalid_value,
):
    response = client.post(
        "/interviews",
        json={
            **valid_interview_data,
            field: invalid_value,
        },
    )

    assert response.status_code == 422

    errors = response.json()["detail"]

    assert any(field in error["loc"] for error in errors)

    assert client.get("/interviews").json() == []


def test_update_interview(client, created_interview, valid_interview_data):
    interview_id = created_interview["id"]

    response = client.put(
        f"/interviews/{interview_id}",
        json={
            **valid_interview_data,
            "duration_minutes": 90,
            "interviewer_name": "Jane Doe",
            "feedback": "Excellent performance",
            "status": "COMPLETED",
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["id"] == interview_id
    assert result["duration_minutes"] == 90
    assert result["interviewer_name"] == "Jane Doe"
    assert result["feedback"] == "Excellent performance"
    assert result["status"] == "COMPLETED"

    assert result["application_id"] == (created_interview["application_id"])

    assert result["created_at"] == created_interview["created_at"]

    assert client.get(f"/interviews/{interview_id}").json() == result


def test_update_interview_status(client, created_interview):
    interview_id = created_interview["id"]

    response = client.patch(
        f"/interviews/{interview_id}/status",
        json={"status": "COMPLETED"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "COMPLETED"

    assert client.get(f"/interviews/{interview_id}").json()["status"] == "COMPLETED"


def test_invalid_interview_status_transition(client, created_interview):
    interview_id = created_interview["id"]

    response = client.patch(
        f"/interviews/{interview_id}/status",
        json={"status": "COMPLETED"},
    )

    assert response.status_code == 200

    response = client.patch(
        f"/interviews/{interview_id}/status",
        json={"status": "SCHEDULED"},
    )

    assert response.status_code == 409

    assert client.get(f"/interviews/{interview_id}").json()["status"] == "COMPLETED"


def test_delete_interview(client, created_interview):
    interview_id = created_interview["id"]

    response = client.delete(f"/interviews/{interview_id}")

    assert response.status_code == 204
    assert response.content == b""

    response = client.get(f"/interviews/{interview_id}")

    assert response.status_code == 404
    assert client.get("/interviews").json() == []


def test_delete_nonexistent_interview(client):
    response = client.delete("/interviews/999")

    assert response.status_code == 404


def test_application_cascade_delete(
    client,
    application_data,
    valid_interview_data,
    created_interview,
):
    first_app_id = created_interview["application_id"]

    response = client.post(
        "/interviews",
        json={
            **valid_interview_data,
            "round_number": 2,
        },
    )

    assert response.status_code == 201

    second_interview_id = response.json()["id"]

    # Create another application.
    response = client.post(
        "/applications",
        json=application_data,
    )

    assert response.status_code == 201

    second_app_id = response.json()["id"]

    response = client.patch(
        f"/applications/{second_app_id}/status",
        json={"status": "SHORTLISTED"},
    )

    assert response.status_code == 200

    # Create an interview for the second application.
    response = client.post(
        "/interviews",
        json={
            **valid_interview_data,
            "application_id": second_app_id,
        },
    )

    assert response.status_code == 201

    unrelated_interview = response.json()

    # Delete only the first application.
    response = client.delete(f"/applications/{first_app_id}")

    assert response.status_code == 204
    assert response.content == b""

    assert client.get(f"/applications/{first_app_id}").status_code == 404

    assert client.get(f"/interviews/{created_interview['id']}").status_code == 404

    assert client.get(f"/interviews/{second_interview_id}").status_code == 404

    # Verify unrelated data was not deleted.
    assert client.get(f"/applications/{second_app_id}").status_code == 200

    assert client.get("/interviews").json() == [unrelated_interview]
