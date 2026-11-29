from datetime import datetime, timezone
from functools import wraps

from bson import ObjectId
from bson.errors import InvalidId
from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)
from pymongo.errors import DuplicateKeyError
from werkzeug.security import check_password_hash, generate_password_hash

from ..db import get_db

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.before_app_request
def load_user():
    g.user = None
    uid = session.get("user_id")
    if not uid:
        return
    try:
        g.user = get_db().users.find_one({"_id": ObjectId(uid)})
    except InvalidId:
        session.clear()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Silakan login terlebih dahulu.", "info")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def _next_aman(target):
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("books.index")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        error = None
        if len(username) < 3:
            error = "Username minimal 3 karakter."
        elif len(password) < 6:
            error = "Password minimal 6 karakter."

        if error is None:
            try:
                get_db().users.insert_one({
                    "username": username,
                    "password_hash": generate_password_hash(password),
                    "created_at": datetime.now(timezone.utc),
                })
            except DuplicateKeyError:
                error = "Username sudah dipakai."
            else:
                flash("Registrasi berhasil, silakan login.", "success")
                return redirect(url_for("auth.login"))

        flash(error, "danger")
        return render_template("register.html"), 400
    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().users.find_one({"username": username})

        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Username atau password salah.", "danger")
            return render_template("login.html"), 401

        session.clear()
        session["user_id"] = str(user["_id"])
        flash(f"Selamat datang, {user['username']}.", "success")
        return redirect(_next_aman(request.args.get("next")))
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Anda sudah logout.", "info")
    return redirect(url_for("books.index"))
