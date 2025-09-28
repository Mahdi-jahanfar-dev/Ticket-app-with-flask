from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_restx import Api
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os

db = SQLAlchemy()
jwt = JWTManager()

def create_app():
    load_dotenv()
    app = Flask(__name__)

    api = Api(app, version="1.0", title="Ticket API", description="API for tickets")

    # Config
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "change-me")

    # Extensions
    db.init_app(app)
    jwt.init_app(app)

    # Blueprints
    from app.routes.auth import auth_ns
    from app.routes.tickets import tickets_ns
    api.add_namespace(auth_ns, path="/auth")
    api.add_namespace(tickets_ns, path="/tickets")
    
    return app
