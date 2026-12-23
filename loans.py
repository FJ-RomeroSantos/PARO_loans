from flask import Blueprint
from flask_login import login_required

loans_bp = Blueprint("loans", __name__)


@loans_bp.route("/calculator")
@login_required
def calculator():
    return "Coming soon"


@loans_bp.route("/request", methods=["GET", "POST"])
@login_required
def request_loan():
    return "Coming soon"


@loans_bp.route("/my-applications")
@login_required
def my_applications():
    return "Coming soon"
