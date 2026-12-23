from datetime import date

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)  # always lowercase
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="user")  # "user" or "admin"

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class LoanType(db.Model):
    id = db.Column(db.String(20), primary_key=True)  # "personal", "auto", "education"
    name = db.Column(db.String(50), nullable=False)
    annual_rate = db.Column(db.Float, nullable=False)  # 12 means 12%
    min_amount = db.Column(db.Float, nullable=False)
    max_amount = db.Column(db.Float, nullable=False)
    min_months = db.Column(db.Integer, nullable=False)
    max_months = db.Column(db.Integer, nullable=False)


class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    created_on = db.Column(db.Date, nullable=False, default=date.today)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    loan_type_id = db.Column(db.String(20), db.ForeignKey("loan_type.id"), nullable=False)

    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    monthly_income = db.Column(db.Float, nullable=False)

    amount = db.Column(db.Float, nullable=False)
    months = db.Column(db.Integer, nullable=False)
    annual_rate = db.Column(db.Float, nullable=False)
    monthly_payment = db.Column(db.Float, nullable=False)
    total_payment = db.Column(db.Float, nullable=False)
    total_interest = db.Column(db.Float, nullable=False)

    status = db.Column(db.String(10), nullable=False, default="pending")  # pending, approved, rejected

    user = db.relationship("User", backref="applications")
    loan_type = db.relationship("LoanType")
