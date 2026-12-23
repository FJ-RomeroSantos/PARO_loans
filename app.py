import json
import os

from flask import Flask

from extensions import csrf, db, login_manager
from models import LoanType, User


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-key")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///paro.db"
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "warning"

    from admin import admin_bp
    from auth import auth_bp
    from loans import loans_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(loans_bp)
    app.register_blueprint(admin_bp)

    @app.template_filter("money")
    def money(value):
        return f"${value:,.2f}"

    with app.app_context():
        db.create_all()
        seed_data(app)

    return app


def seed_data(app):
    """Add the demo accounts and the loan types if the database is empty."""
    if User.query.count() == 0:
        admin = User(name="PARO Admin", username="admin", role="admin")
        admin.set_password("admin123")
        user = User(name="Demo User", username="user", role="user")
        user.set_password("user123")
        db.session.add_all([admin, user])

    if LoanType.query.count() == 0:
        path = os.path.join(app.root_path, "data", "loan-types.json")
        with open(path, encoding="utf-8") as file:
            for item in json.load(file)["loanTypes"]:
                db.session.add(LoanType(
                    id=item["id"],
                    name=item["name"],
                    annual_rate=item["annualRate"],
                    min_amount=item["minAmount"],
                    max_amount=item["maxAmount"],
                    min_months=item["minMonths"],
                    max_months=item["maxMonths"],
                ))

    db.session.commit()


if __name__ == "__main__":
    create_app().run(debug=True, port=5001)
