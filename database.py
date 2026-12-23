"""SQLAlchemy modeli in povezava za E-UDI Streamlit aplikacijo."""

from datetime import datetime
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DATABASE_URL = "sqlite:///instance/eudi.db"

engine = create_engine(DATABASE_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True)
    ident = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    manufacturer = Column(String(255), nullable=False)
    risk_class = Column(
        Enum("I", "IIa", "IIb", "III", name="risk_class"), nullable=False
    )
    udi_di = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(100), nullable=False)

    udi_records = relationship(
        "UDIRecord", back_populates="device", cascade="all, delete-orphan"
    )
    documents = relationship(
        "ComplianceDocument", back_populates="device", cascade="all, delete-orphan"
    )


class UDIRecord(Base):
    __tablename__ = "udi_records"

    id = Column(Integer, primary_key=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    udi_pi = Column(String(100), nullable=False)
    serial_number = Column(String(100))
    lot = Column(String(100))
    expiry_date = Column(Date, nullable=False)
    production_date = Column(Date)
    quantity = Column(Integer, nullable=False, default=1)
    delivery_date = Column(Date, nullable=False)
    supplier = Column(String(255), nullable=False)
    location = Column(String(100), nullable=False)
    department = Column(String(100))
    patient_id = Column(String(100))
    implant_date = Column(Date)
    status = Column(
        Enum(
            "v skladišču",
            "izdan",
            "porabljen",
            "uničen",
            name="udi_status",
        ),
        nullable=False,
        default="v skladišču",
    )

    device = relationship("Device", back_populates="udi_records")


class ComplianceDocument(Base):
    __tablename__ = "compliance_documents"

    id = Column(Integer, primary_key=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    document_type = Column(
        Enum("izjava o skladnosti", "CE certifikat", name="document_type"),
        nullable=False,
    )
    document_number = Column(String(100), nullable=False)
    issue_date = Column(Date, nullable=False)
    valid_until = Column(Date)
    notified_body = Column(String(255))
    file_path = Column(String(500), nullable=False)
    received_date = Column(Date, nullable=False)
    checked_by = Column(String(100), nullable=False)
    check_result = Column(
        Enum("ustrezno", "neustrezno", "pogojno", name="check_result"),
        nullable=False,
    )

    device = relationship("Device", back_populates="documents")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    role = Column(
        Enum(
            "skladiščnik",
            "nabava",
            "skladnost",
            "admin",
            name="user_role",
        ),
        nullable=False,
    )
    department = Column(String(100), nullable=False)
    active = Column(Boolean, default=True)


def init_db():
    """Ustvari tabele in osnovnega uporabnika."""
    import os

    os.makedirs("instance", exist_ok=True)
    Base.metadata.create_all(engine)
    with SessionLocal() as session:
        if not session.query(User).first():
            session.add(
                User(
                    full_name="Admin",
                    role="admin",
                    department="Nabavna služba",
                )
            )
            session.commit()
