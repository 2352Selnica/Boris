from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import Device, UDIRecord
from app.services.udi_parser import parse_udi, UDIParseError
from app.services.validation import validate_udi_record

udi_bp = Blueprint("udi", __name__)


@udi_bp.route("/scan", methods=["GET", "POST"])
def scan():
    parsed = None
    if request.method == "POST":
        raw_udi = request.form.get("raw_udi", "")
        try:
            parsed = parse_udi(raw_udi)
            device = Device.query.filter_by(udi_di=parsed["udi_di"]).first()
            return render_template(
                "scan_result.html", parsed=parsed, device=device
            )
        except UDIParseError as e:
            flash(str(e), "error")
    return render_template("scan.html", parsed=parsed)


@udi_bp.route("/record/new", methods=["POST"])
def new_record():
    data = request.form.to_dict()
    errors = validate_udi_record(data)
    if errors:
        for e in errors:
            flash(e, "error")
        return redirect(url_for("udi.scan"))

    record = UDIRecord(
        device_id=int(data["device_id"]),
        udi_pi=data["udi_pi"],
        lot=data.get("lot") or None,
        serial_number=data.get("serial_number") or None,
        expiry_date=datetime.strptime(data["expiry_date"], "%Y-%m-%d").date(),
        quantity=int(data.get("quantity", 1)),
        delivery_date=datetime.strptime(data["delivery_date"], "%Y-%m-%d").date(),
        supplier=data["supplier"],
        location=data["location"],
        department=data.get("department"),
    )
    db.session.add(record)
    db.session.commit()
    flash("UDI zapis je bil uspešno dodan.", "success")
    return redirect(url_for("devices.device_detail", device_id=record.device_id))
