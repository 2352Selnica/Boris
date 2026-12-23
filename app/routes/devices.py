from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import Device
from app.services.validation import validate_device_data

devices_bp = Blueprint("devices", __name__)


@devices_bp.route("/")
def list_devices():
    devices = Device.query.order_by(Device.name).all()
    return render_template("devices_list.html", devices=devices)


@devices_bp.route("/new", methods=["GET", "POST"])
def new_device():
    if request.method == "POST":
        data = request.form.to_dict()
        errors = validate_device_data(data)
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("device_form.html", data=data)

        device = Device(
            ident=data["ident"],
            name=data["name"],
            manufacturer=data["manufacturer"],
            risk_class=data["risk_class"],
            udi_di=data["udi_di"],
            created_by=data.get("created_by", "system"),
        )
        db.session.add(device)
        db.session.commit()
        flash("Pripomoček je bil uspešno dodan.", "success")
        return redirect(url_for("devices.device_detail", device_id=device.id))

    return render_template("device_form.html", data={})


@devices_bp.route("/<int:device_id>")
def device_detail(device_id):
    device = Device.query.get_or_404(device_id)
    return render_template("device_detail.html", device=device)
