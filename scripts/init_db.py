"""Inicializacija podatkovne baze z osnovnimi podatki."""

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    db.create_all()
    if not User.query.first():
        db.session.add(
            User(
                full_name="Admin",
                role="admin",
                department="Nabavna služba",
            )
        )
        db.session.commit()
    print("Podatkovna baza je bila uspešno inicializirana.")
