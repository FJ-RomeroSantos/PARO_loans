from models import User


def test_register_hashes_password_and_ignores_role(app, client):
    client.post("/register", data={
        "name": "Ana",
        "username": "Ana",
        "password": "secret123",
        "role": "admin",  # someone trying to become admin
    })

    with app.app_context():
        user = User.query.filter_by(username="ana").first()
        assert user is not None
        assert user.password_hash != "secret123"
        assert user.check_password("secret123")
        assert user.role == "user"


def test_wrong_password_does_not_log_in(client, login):
    login("user", "wrong-password")
    response = client.get("/home")
    assert response.status_code == 302  # sent back to the login page


def test_correct_password_logs_in(client, login):
    login("user", "user123")
    response = client.get("/home")
    assert response.status_code == 200
    assert b"Demo User" in response.data


def test_duplicate_username_is_rejected(app, client):
    response = client.post("/register", data={
        "name": "Other", "username": "ADMIN", "password": "secret123",
    })
    assert b"already in use" in response.data
    with app.app_context():
        assert User.query.filter_by(username="admin").count() == 1
