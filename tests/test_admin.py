import pytest

from extensions import db
from models import Application, User


@pytest.fixture
def application_id(app):
    """Save one pending application directly in the database."""
    with app.app_context():
        user = User.query.filter_by(username="user").one()
        application = Application(
            user_id=user.id, loan_type_id="personal", full_name="Ana Lopez",
            email="ana@example.com", phone="5512345678", monthly_income=2000,
            amount=5000, months=24, annual_rate=12,
            monthly_payment=235.37, total_payment=5648.82, total_interest=648.82,
        )
        db.session.add(application)
        db.session.commit()
        return application.id


def get_status(app, application_id):
    with app.app_context():
        return db.session.get(Application, application_id).status


def test_normal_user_cannot_use_admin_panel(app, client, login, application_id):
    login("user", "user123")
    assert client.get("/admin").status_code == 403
    response = client.post(f"/admin/{application_id}/status", data={"status": "approved"})
    assert response.status_code == 403
    assert get_status(app, application_id) == "pending"


def test_admin_can_approve(app, client, login, application_id):
    login("admin", "admin123")
    client.post(f"/admin/{application_id}/status", data={"status": "approved"})
    assert get_status(app, application_id) == "approved"


def test_invalid_status_is_rejected(app, client, login, application_id):
    login("admin", "admin123")
    response = client.post(f"/admin/{application_id}/status", data={"status": "hacked"})
    assert response.status_code == 400
    assert get_status(app, application_id) == "pending"
