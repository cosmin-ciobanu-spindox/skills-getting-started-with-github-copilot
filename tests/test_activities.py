import pytest


def test_root_redirects_to_the_activity_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {
        "Chess Club": {
            "description": "Chess",
            "schedule": "Friday",
            "max_participants": 5,
            "participants": ["student@example.com", "other@example.com"],
        }
    }


def test_signup_adds_a_participant(client, activity_data):
    email = "new@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for Chess Club"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
        email,
    ]


def test_duplicate_signup_is_rejected_without_changes(client, activity_data):
    email = "student@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
    ]


def test_signup_for_unknown_activity_returns_not_found(client, activity_data):
    email = "new@example.com"

    response = client.post("/activities/Unknown/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
    ]


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_signup_and_unregister_require_email(client, activity_data, method):
    response = client.request(method, "/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
    ]
