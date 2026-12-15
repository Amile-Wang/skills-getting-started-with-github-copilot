"""Backend tests for the Mergington High School activities API (AAA pattern)."""
import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    # The app keeps state in memory, so restore it around every test
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_get_activities_returns_all_activities():
    # Arrange
    expected_name = "Chess Club"

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert expected_name in data
    assert len(data) == len(activities)


def test_signup_adds_participant():
    # Arrange
    email = "new.student@mergington.edu"

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email in activities["Chess Club"]["participants"]


def test_signup_twice_is_rejected():
    # Arrange
    email = "michael@mergington.edu"  # already in Chess Club

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert activities["Chess Club"]["participants"].count(email) == 1


def test_signup_unknown_activity_returns_404():
    # Arrange
    email = "someone@mergington.edu"

    # Act
    response = client.post("/activities/Nope/signup", params={"email": email})

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant():
    # Arrange
    email = "daniel@mergington.edu"

    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_not_signed_up_returns_400():
    # Arrange
    email = "ghost@mergington.edu"

    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": email})

    # Assert
    assert response.status_code == 400


def test_unregister_unknown_activity_returns_404():
    # Arrange
    email = "someone@mergington.edu"

    # Act
    response = client.delete("/activities/Nope/unregister", params={"email": email})

    # Assert
    assert response.status_code == 404
