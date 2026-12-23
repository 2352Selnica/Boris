import pytest
from app import create_app, db
from app.models import Device


@pytest.fixture
def app():
    app = create_app()
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


def test_create_device(app):
    with app.app_context():
        device = Device(
            ident="12345",
            name="Test pripomoček",
            manufacturer="Test proizvajalec",
            risk_class="IIa",
            udi_di="00867770000261",
            created_by="admin",
        )
        db.session.add(device)
        db.session.commit()
        assert Device.query.count() == 1
