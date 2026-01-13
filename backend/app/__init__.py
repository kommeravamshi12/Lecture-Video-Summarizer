from flask import Flask
from flask_cors import CORS
from .config import Settings
from .routes import api_bp

def create_app():
    app = Flask(__name__)
    CORS(app)

    settings = Settings()  # loads env vars
    app.config["SETTINGS"] = settings

    app.register_blueprint(api_bp, url_prefix="/api")
    return app
