from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from decorators import admin_required
from extensions import db
from models import Application

admin_bp = Blueprint("admin", __name__)

FILTERS = ["all", "pending", "approved", "rejected"]


@admin_bp.route("/admin")
@admin_required
def panel():
    current_filter = request.args.get("status", "all")
    if current_filter not in FILTERS:
        current_filter = "all"

    query = Application.query.order_by(Application.id.desc())
    if current_filter != "all":
        query = query.filter_by(status=current_filter)

    return render_template(
        "admin.html", applications=query.all(), filters=FILTERS, current_filter=current_filter
    )


@admin_bp.route("/admin/<int:application_id>/status", methods=["POST"])
@admin_required
def update_status(application_id):
    application = db.get_or_404(Application, application_id)
    new_status = request.form.get("status")

    if new_status not in ("approved", "rejected"):
        abort(400)

    application.status = new_status
    db.session.commit()
    flash(f"Application {application.id} was {new_status}.", "success")
    return redirect(url_for("admin.panel"))
