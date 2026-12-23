from datetime import datetime
from app import db


class Device(db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)
    ident = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    manufacturer = db.Column(db.String(255), nullable=False)
    risk_class = db.Column(
        db.Enum("I", "IIa", "IIb", "III", name="risk_class"), nullable=False
    )
    udi_di = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.String(100), nullable=False)

    udi_records = db.relationship(
        "UDIRecord", backref="device", lazy=True, cascade="all, delete-orphan"
    )
    documents = db.relationship(
        "ComplianceDocument", backref="device", lazy=True, cascade="all, delete-orphan"
    )


class UDIRecord(db.Model):
    __tablename__ = "udi_records"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey("devices.id"), nullable=False)
    udi_pi = db.Column(db.String(100), nullable=False)
    serial_number = db.Column(db.String(100))
    lot = db.Column(db.String(100))
    expiry_date = db.Column(db.Date, nullable=False)
    production_date = db.Column(db.Date)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    delivery_date = db.Column(db.Date, nullable=False)
    supplier = db.Column(db.String(255), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100))
    patient_id = db.Column(db.String(100))
    implant_date = db.Column(db.Date)
    status = db.Column(
        db.Enum(
            "v skladišču",
            "izdan",
            "porabljen",
            "uničen",
            name="udi_status",
        ),
        nullable=False,
        default="v skladišču",
    )


class ComplianceDocument(db.Model):
    __tablename__ = "compliance_documents"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.Integer, db.ForeignKey("devices.id"), nullable=False)
    document_type = db.Column(
        db.Enum(
            "izjava o skladnosti",
            "CE certifikat",
            name="document_type",
        ),
        nullable=False,
    )
    document_number = db.Column(db.String(100), nullable=False)
    issue_date = db.Column(db.Date, nullable=False)
    valid_until = db.Column(db.Date)
    notified_body = db.Column(db.String(255))
    file_path = db.Column(db.String(500), nullable=False)
    received_date = db.Column(db.Date, nullable=False)
    checked_by = db.Column(db.String(100), nullable=False)
    check_result = db.Column(
        db.Enum("ustrezno", "neustrezno", "pogojno", name="check_result"),
        nullable=False,
    )


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    role = db.Column(
        db.Enum(
            "skladiščnik",
            "nabava",
            "skladnost",
            "admin",
            name="user_role",
        ),
        nullable=False,
    )
    department = db.Column(db.String(100), nullable=False)
    active = db.Column(db.Boolean, default=True)
