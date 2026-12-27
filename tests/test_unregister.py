def test_unregister_removes_only_the_selected_participant(client, activity_data):
    email = "student@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]


def test_unregister_removes_duplicate_entries(client, activity_data):
    email = "student@example.com"
    activity_data["Chess Club"]["participants"].append(email)

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]


def test_student_can_sign_up_again_after_unregistering(client, activity_data):
    email = "student@example.com"
    unregister = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    assert unregister.status_code == 200

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert email in activity_data["Chess Club"]["participants"]


def test_unregister_unknown_activity_returns_not_found(client):
    email = "student@example.com"

    response = client.delete("/activities/Unknown/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_unknown_participant_returns_not_found_without_changes(client, activity_data):
    email = "missing@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
    ]
