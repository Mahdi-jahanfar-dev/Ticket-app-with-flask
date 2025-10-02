from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask_restx import Api, Resource, fields, Namespace
from app import db
from app.models import Ticket


api = Api(title="Ticket API", version="1.0", description="Ticket operations")
tickets_ns = Namespace("tickets", description="Ticket operations")
api.add_namespace(tickets_ns)

VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"closed", "in_progress", "open"}

ticket_model = tickets_ns.model(
    "Ticket",
    {
        "id": fields.Integer(readOnly=True),
        "title": fields.String(required=True, description="Ticket title"),
        "description": fields.String(description="Ticket description"),
        "priority": fields.String(description="Ticket priority"),
        "status": fields.String(description="Ticket status"),
        "created_at": fields.String(description="Creation datetime"),
        "updated_at": fields.String(description="Last update datetime"),
        "owner_id": fields.Integer(readOnly=True),
    },
)

ticket_query_model = tickets_ns.model(
    "TicketQuery",
    {
        "status": fields.String(description="Filter by status"),
        "priority": fields.String(description="Filter by priority"),
    },
)


# create ticket route
@tickets_ns.route("", methods=["POST"])
class TicketCreate(Resource):
    @tickets_ns.doc("create_ticket")
    @tickets_ns.expect(ticket_model, validate=True)
    @tickets_ns.marshal_with(ticket_model, code=201)
    @jwt_required()
    def post(self):
        """Create a new ticket"""
        data = request.get_json()
        user_id = get_jwt_identity()
        ticket = Ticket(owner_id=user_id, **data)
        db.session.add(ticket)
        db.session.commit()
        return ticket, 201


# list of tickets with filter route
@tickets_ns.route("", methods=["GET"])
class TicketList(Resource):
    @tickets_ns.doc("list_tickets")
    @tickets_ns.expect(ticket_query_model, validate=False)
    @tickets_ns.marshal_list_with(ticket_model)
    @jwt_required()
    def get(self):
        """List tickets with optional filters"""
        user_id = get_jwt_identity()
        status = request.args.get("status")
        priority = request.args.get("priority")

        q = Ticket.query.filter_by(owner_id=user_id)
        if status:
            q = q.filter_by(status=status)
        if priority:
            q = q.filter_by(priority=priority)

        tickets = q.order_by(Ticket.created_at.desc()).all()
        return tickets


# patch route
@tickets_ns.route("/<int:ticket_id>", methods=["patch", "delete"])
class TicketUpdateDelete(Resource):
    @tickets_ns.doc("update_ticket")
    @tickets_ns.expect(ticket_model, validate=False)
    @tickets_ns.marshal_with(ticket_model)
    @jwt_required()
    def patch(self, ticket_id):
        """Update a ticket partially"""
        data = request.get_json()
        user_id = get_jwt_identity()
        ticket = Ticket.query.get(ticket_id)
        if not ticket:
            tickets_ns.abort(404, "Ticket not found")
        if ticket.owner_id != int(user_id):
            tickets_ns.abort(403, "Forbidden")

        for key, value in data.items():
            setattr(ticket, key, value)

        db.session.commit()
        return ticket

    # delete route
    @tickets_ns.doc("delete_ticket")
    @jwt_required()
    def delete(self, ticket_id):
        """Delete a ticket"""
        user_id = get_jwt_identity()
        ticket = Ticket.query.get(ticket_id)
        if not ticket:
            tickets_ns.abort(404, "Ticket not found")
        if ticket.owner_id != int(user_id):
            tickets_ns.abort(403, "Forbidden")

        db.session.delete(ticket)
        db.session.commit()
        return {"msg": "Ticket deleted"}, 200
