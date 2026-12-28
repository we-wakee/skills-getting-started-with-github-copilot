from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src import app as activity_app


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(
        activity_app,
        "activities",
        deepcopy(activity_app.activities),
    )
    return TestClient(activity_app.app)


def test_get_activities_returns_activity_details(client: TestClient) -> None:
    # Arrange
    expected_activity = "Chess Club"

    # Act
    response = client.get("/activities")
    activities = response.json()

    # Assert
    assert response.status_code == 200
    assert expected_activity in activities
    assert "michael@mergington.edu" in activities[expected_activity]["participants"]
    assert activities[expected_activity]["max_participants"] == 12


def test_signup_registers_participant_and_rejects_duplicate(
    client: TestClient,
) -> None:
    # Arrange
    email = "new-student@mergington.edu"

    # Act
    signup_response = client.post(
        "/activities/Basketball Club/signup",
        params={"email": email},
    )
    duplicate_response = client.post(
        "/activities/Basketball Club/signup",
        params={"email": email},
    )
    activities = client.get("/activities").json()

    # Assert
    assert signup_response.status_code == 200
    assert duplicate_response.status_code == 409
    assert email in activities["Basketball Club"]["participants"]


def test_signup_rejects_unknown_activity(client: TestClient) -> None:
    # Arrange
    email = "new-student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant_from_activities(client: TestClient) -> None:
    # Arrange
    email = "michael@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Chess Club/participants",
        params={"email": email},
    )
    participants = client.get("/activities").json()["Chess Club"]["participants"]

    # Assert
    assert response.status_code == 200
    assert email not in participants


@pytest.mark.parametrize(
    ("activity_name", "email"),
    [
        ("Unknown", "student@mergington.edu"),
        ("Chess Club", "not-signed-up@mergington.edu"),
    ],
)
def test_unregister_rejects_unknown_activity_or_participant(
    client: TestClient,
    activity_name: str,
    email: str,
) -> None:
    # Arrange
    endpoint = f"/activities/{activity_name}/participants"

    # Act
    response = client.delete(
        endpoint,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
