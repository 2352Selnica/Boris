from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(config_object="app.config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)

    from app.routes.main import main_bp
    from app.routes.devices import devices_bp
    from app.routes.udi import udi_bp
    from app.routes.documents import documents_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(devices_bp, url_prefix="/devices")
    app.register_blueprint(udi_bp, url_prefix="/udi")
    app.register_blueprint(documents_bp, url_prefix="/documents")

    return app
