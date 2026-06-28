from flask import Blueprint, render_template, request, redirect, url_for, flash, g
from services import authentication_service as auth_service
from models import audit_log as audit_log_model

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.get("user"):
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        identifier = request.form.get("identifier", "")
        password = request.form.get("password", "")
        user = auth_service.authenticate(identifier, password)
        if user:
            auth_service.login_session(user)
            audit_log_model.log_action(user.id, "login")
            flash(f"Welcome back, {user.full_name}! 🕵️", "success")
            next_url = request.args.get("next") or url_for("dashboard.home")
            return redirect(next_url)
        flash("Invalid username/email or password.", "danger")

    return render_template("auth/login.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.get("user"):
        return redirect(url_for("dashboard.home"))

    if request.method == "POST":
        user, errors = auth_service.register_user(
            username=request.form.get("username", ""),
            email=request.form.get("email", ""),
            full_name=request.form.get("full_name", ""),
            password=request.form.get("password", ""),
            confirm_password=request.form.get("confirm_password", ""),
        )
        if errors:
            for e in errors:
                flash(e, "danger")
        else:
            auth_service.login_session(user)
            audit_log_model.log_action(user.id, "register")
            flash("Welcome to the National Cyber Investigation Center, Trainee! 🛡️", "success")
            return redirect(url_for("dashboard.home"))

    return render_template("auth/register.html")


@bp.route("/logout")
def logout():
    if g.get("user"):
        audit_log_model.log_action(g.user.id, "logout")
    auth_service.logout_session()
    flash("You've been logged out. Stay safe out there!", "info")
    return redirect(url_for("auth.login"))


@bp.route("/forgot-password")
def forgot_password():
    return render_template("auth/forgot_password.html")
