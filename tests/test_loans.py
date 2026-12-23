import pytest

from loans import calculate_loan
from models import Application

VALID_FORM = {
    "loan_type": "personal", "amount": "5000", "months": "24",
    "full_name": "Ana Lopez", "email": "ana@example.com",
    "phone": "5512345678", "monthly_income": "2000",
}


def test_calculate_loan():
    assert calculate_loan(5000, 24, 12) == {
        "monthly_payment": 235.37,
        "total_payment": 5648.82,
        "total_interest": 648.82,
    }


def test_server_ignores_payment_sent_by_browser(app, client, login):
    login("user", "user123")
    client.post("/request", data={**VALID_FORM, "monthly_payment": "1", "status": "approved"})

    with app.app_context():
        application = Application.query.one()
        assert application.monthly_payment == 235.37
        assert application.status == "pending"
        assert application.user.username == "user"


@pytest.mark.parametrize("field, value", [
    ("amount", "999999"), ("amount", "nan"), ("months", "12.5"), ("months", "1"),
    ("loan_type", "fake"), ("monthly_income", "inf"), ("email", "no-at-sign"),
])
def test_invalid_application_is_not_saved(app, client, login, field, value):
    login("user", "user123")
    client.post("/request", data={**VALID_FORM, field: value})
    with app.app_context():
        assert Application.query.count() == 0


def test_users_only_see_their_own_applications(client, login):
    login("user", "user123")
    client.post("/request", data=VALID_FORM)
    assert b"Personal Loan" in client.get("/my-applications").data

    client.post("/logout")
    login("admin", "admin123")
    assert b"no applications yet" in client.get("/my-applications").data
