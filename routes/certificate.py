from flask import Blueprint, render_template, g, send_file, abort
from models import certificate as certificate_model
from utils.decorators import login_required

bp = Blueprint("certificate", __name__, url_prefix="/certificates")


@bp.route("/")
@login_required
def list_certificates():
    certs = certificate_model.all_for_user(g.user.id)
    return render_template("learning/certificate.html", certificates=certs)


@bp.route("/<int:cert_id>/download")
@login_required
def download(cert_id):
    from models import query_one
    cert = query_one("SELECT * FROM certificates WHERE id = ? AND user_id = ?", (cert_id, g.user.id))
    if not cert:
        abort(404)
    return send_file(cert["file_path"], as_attachment=True,
                      download_name=f"CyberShield_Certificate_{cert['serial_number']}.pdf")
