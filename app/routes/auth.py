from flask_restx import Namespace, Resource, fields
from flask import request
from app import db
from app.models import User
from sqlalchemy.exc import IntegrityError
from flask_jwt_extended import create_access_token

auth_ns = Namespace("auth", description="Authentication operations")

register_model = auth_ns.model(
    "Register",
    {
        "username": fields.String(required=True, description="Username"),
        "password": fields.String(required=True, description="Password"),
        "password_2": fields.String(required=True, description="Repeat password"),
    },
)

register_response_model = auth_ns.model(
    "RegisterResponse",
    {
        "msg": fields.String(description="Message"),
        "username": fields.String(description="Created username"),
    },
)

login_model = auth_ns.model(
    "Login",
    {
        "username": fields.String(required=True, description="Username"),
        "password": fields.String(required=True, description="Password"),
    },
)

login_response_model = auth_ns.model(
    "LoginResponse",
    {
        "access_token": fields.String(description="JWT access token"),
    },
)


# user register route
@auth_ns.route("/register")
class Register(Resource):
    @auth_ns.expect(register_model)
    @auth_ns.marshal_with(register_response_model, code=201)
    def post(self):
        data = request.get_json() or {}
        username = data.get("username")
        password = data.get("password")
        password_2 = data.get("password_2")

        if not username or not password:
            auth_ns.abort(400, "username and password required")

        if password != password_2:
            auth_ns.abort(400, "passwords do not match")

        user = User(username=username)
        user.set_password(password)
        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            auth_ns.abort(400, "username already exists")

        return {"msg": "user created", "username": user.username}, 201


# user login route
@auth_ns.route("/login")
class Login(Resource):
    @auth_ns.expect(login_model)
    @auth_ns.marshal_with(login_response_model)
    def post(self):
        data = request.get_json() or {}
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            auth_ns.abort(400, "username and password required")

        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            auth_ns.abort(401, "invalid credentials")

        access_token = create_access_token(identity=str(user.id))
        return {"access_token": access_token}, 200
