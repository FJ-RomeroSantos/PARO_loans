from flask import Blueprint

from decorators import admin_required

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin")
@admin_required
def panel():
    return "Coming soon"


@admin_bp.route("/admin/<int:application_id>/status", methods=["POST"])
@admin_required
def update_status(application_id):
    return "Coming soon"
