import math

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from extensions import db
from models import Application, LoanType

loans_bp = Blueprint("loans", __name__)


def calculate_loan(amount, months, annual_rate):
    """Return the monthly payment, total payment and total interest."""
    monthly_rate = annual_rate / 100 / 12
    monthly = amount * monthly_rate / (1 - (1 + monthly_rate) ** -months)
    total = monthly * months
    return {
        "monthly_payment": round(monthly, 2),
        "total_payment": round(total, 2),
        "total_interest": round(total - amount, 2),
    }


def validate_loan(loan_type, amount_text, months_text):
    """Return (amount, months, error). error is None when everything is fine."""
    if loan_type is None:
        return None, None, "Please select a loan type."

    try:
        amount = round(float(amount_text), 2)
        months = int(months_text)  # int("12.5") fails, so decimals are rejected
    except (ValueError, OverflowError):
        return None, None, "Please enter a valid amount and a whole number of months."

    # "nan" and "inf" are valid floats in Python, so we reject them here
    if not math.isfinite(amount) or not loan_type.min_amount <= amount <= loan_type.max_amount:
        return None, None, (
            f"Loan amount must be between ${loan_type.min_amount:,.2f} "
            f"and ${loan_type.max_amount:,.2f}."
        )

    if not loan_type.min_months <= months <= loan_type.max_months:
        return None, None, (
            f"Loan term must be between {loan_type.min_months} "
            f"and {loan_type.max_months} months."
        )

    return amount, months, None


def validate_applicant(form):
    """Return (data, error) for the personal details of the applicant."""
    data = {
        "full_name": form.get("full_name", "").strip(),
        "email": form.get("email", "").strip(),
        "phone": form.get("phone", "").strip(),
    }

    if not data["full_name"] or len(data["full_name"]) > 100:
        return None, "Please enter your full name (100 characters at most)."
    if "@" not in data["email"] or len(data["email"]) > 120:
        return None, "Please enter a valid email."
    if sum(char.isdigit() for char in data["phone"]) < 7 or len(data["phone"]) > 30:
        return None, "Please enter a valid phone number (at least 7 digits)."

    try:
        income = float(form.get("monthly_income", ""))
    except ValueError:
        income = 0
    if not math.isfinite(income) or income <= 0:
        return None, "Please enter a monthly income greater than 0."

    data["monthly_income"] = income
    return data, None


@loans_bp.route("/calculator")
@login_required
def calculator():
    return render_template("calculator.html", loan_types=LoanType.query.all())


@loans_bp.route("/request", methods=["GET", "POST"])
@login_required
def request_loan():
    # request.values reads the URL (GET) or the form (POST)
    loan_type = db.session.get(LoanType, request.values.get("loan_type", ""))
    amount, months, error = validate_loan(
        loan_type, request.values.get("amount", ""), request.values.get("months", "")
    )
    if error:
        flash(error, "danger")
        return redirect(url_for("loans.calculator"))

    # The server always calculates the payment: the browser is never trusted
    payment = calculate_loan(amount, months, loan_type.annual_rate)

    if request.method == "POST":
        applicant, error = validate_applicant(request.form)
        if error:
            flash(error, "danger")
        else:
            db.session.add(Application(
                user_id=current_user.id,
                loan_type_id=loan_type.id,
                amount=amount,
                months=months,
                annual_rate=loan_type.annual_rate,
                **payment,
                **applicant,
            ))
            db.session.commit()
            flash("Application sent.", "success")
            return redirect(url_for("loans.my_applications"))

    return render_template(
        "request.html", loan_type=loan_type, amount=amount, months=months, payment=payment
    )


@loans_bp.route("/my-applications")
@login_required
def my_applications():
    applications = (
        Application.query.filter_by(user_id=current_user.id)
        .order_by(Application.id.desc())
        .all()
    )
    return render_template("my_applications.html", applications=applications)
