from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def admin_required(view):
    """Only admins can open the page. Other logged-in users get a 403."""

    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return view(*args, **kwargs)

    return wrapped
