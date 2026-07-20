"""Flask 应用工厂"""
from flask import Flask
from flask_jwt_extended import JWTManager
from .models import db


def create_app(config_object='config.Config'):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    JWTManager(app)

    from .routes import api
    app.register_blueprint(api, url_prefix='/api/v1')

    with app.app_context():
        db.create_all()

    return app
