from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from extensions import db, login_manager
from models import LoanType, User

auth_bp = Blueprint("auth", __name__)


# Flask-Login uses this to know who is logged in on every request
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("auth.home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("auth.home"))

        flash("Incorrect username or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("auth.home"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not username or not password:
            flash("Please complete all fields.", "danger")
        elif len(name) > 100 or len(username) > 50:
            flash("Name or username is too long.", "danger")
        elif len(password) < 8:
            flash("Password must have at least 8 characters.", "danger")
        elif User.query.filter_by(username=username).first():
            flash("That username is already in use.", "danger")
        else:
            # The role is never read from the form: new accounts are always "user"
            user = User(name=name, username=username, role="user")
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@auth_bp.route("/home")
@login_required
def home():
    return render_template("home.html", loan_types=LoanType.query.all())
