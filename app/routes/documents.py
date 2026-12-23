import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from app import db
from app.models import ComplianceDocument
from app.config import Config

documents_bp = Blueprint("documents", __name__)


@documents_bp.route("/new/<int:device_id>", methods=["GET", "POST"])
def new_document(device_id):
    if request.method == "POST":
        file = request.files.get("document_file")
        if not file or file.filename == "":
            flash("Datoteka je obvezna.", "error")
            return render_template("document_form.html", device_id=device_id)

        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        filename = secure_filename(file.filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        file.save(filepath)

        doc = ComplianceDocument(
            device_id=device_id,
            document_type=request.form["document_type"],
            document_number=request.form["document_number"],
            issue_date=datetime.strptime(
                request.form["issue_date"], "%Y-%m-%d"
            ).date(),
            valid_until=datetime.strptime(
                request.form["valid_until"], "%Y-%m-%d"
            ).date()
            if request.form.get("valid_until")
            else None,
            notified_body=request.form.get("notified_body"),
            file_path=filepath,
            received_date=datetime.strptime(
                request.form["received_date"], "%Y-%m-%d"
            ).date(),
            checked_by=request.form["checked_by"],
            check_result=request.form["check_result"],
        )
        db.session.add(doc)
        db.session.commit()
        flash("Dokument je bil uspešno naložen.", "success")
        return redirect(url_for("devices.device_detail", device_id=device_id))

    return render_template("document_form.html", device_id=device_id)
