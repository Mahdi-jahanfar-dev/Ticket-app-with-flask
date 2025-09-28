from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Ticket
from app.schemas.tickets_schema import TicketSchema

tickets_bp = Blueprint("tickets", __name__)

VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"closed", "in_progress", "open"}


@tickets_bp.route("", methods=["POST"])
@jwt_required()
def create_ticket():

    try:
        schema = TicketSchema()
        data = schema.load(request.get_json() or {})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    user_id = get_jwt_identity()

    title = data.get("title")
    description = data.get("description", "")
    priority = data.get("priority", "medium").lower()
    status = data.get("status", "open")

    if not title:
        return jsonify({"error": "title is required"}), 400
    if priority not in VALID_PRIORITIES:
        return (
            jsonify({"error": f"priority must be one of {list(VALID_PRIORITIES)}"}),
            400,
        )

    ticket = Ticket(
        title=title,
        description=description,
        priority=priority,
        status=status,
        owner_id=user_id,
    )
    db.session.add(ticket)
    db.session.commit()

    return schema.dump(ticket), 201


@tickets_bp.route("", methods=["GET"])
@jwt_required()
def list_tickets():
    user_id = get_jwt_identity()
    status = request.args.get("status")
    priority = request.args.get("priority")

    q = Ticket.query.filter_by(owner_id=user_id)
    if status:
        if status not in VALID_STATUSES:
            return (
                jsonify({"error": f"status must be one of {list(VALID_STATUSES)}"}),
                400,
            )
        q = q.filter_by(status=status)
    if priority:
        if priority not in VALID_PRIORITIES:
            return (
                jsonify({"error": f"priority must be one of {list(VALID_PRIORITIES)}"}),
                400,
            )
        q = q.filter_by(priority=priority)

    tickets = q.order_by(Ticket.created_at.desc()).all()
    result = []
    for t in tickets:
        result.append(
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "priority": t.priority,
                "status": t.status,
                "created_at": t.created_at.isoformat(),
                "updated_at": t.updated_at.isoformat() if t.updated_at else None,
            }
        )

    return jsonify(result), 200


@tickets_bp.route("/<int:ticket_id>", methods=["PATCH"])
@jwt_required()
def update_ticket(ticket_id):
    user_id = get_jwt_identity()
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": "ticket not found"}), 404
    if ticket.owner_id != int(user_id):
        return jsonify({"error": "forbidden"}), 403

    try:
        schema = TicketSchema(partial=True)
        data = schema.load(request.get_json() or {})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    if "title" in data:
        ticket.title = data["title"]
    if "description" in data:
        ticket.description = data["description"]
    if "priority" in data:
        p = data["priority"].lower()
        if p not in VALID_PRIORITIES:
            return (
                jsonify({"error": f"priority must be one of {list(VALID_PRIORITIES)}"}),
                400,
            )
        ticket.priority = p
    if "status" in data:
        s = data["status"]
        if s not in VALID_STATUSES:
            return (
                jsonify({"error": f"status must be one of {list(VALID_STATUSES)}"}),
                400,
            )
        ticket.status = s

    db.session.commit()
    return jsonify({"msg": "ticket updated"}), 200


@tickets_bp.route("/<int:ticket_id>", methods=["DELETE"])
@jwt_required()
def delete_ticket(ticket_id):
    user_id = get_jwt_identity()
    ticket = Ticket.query.get(ticket_id)
    if not ticket:
        return jsonify({"error": "ticket not found"}), 404
    if ticket.owner_id != int(user_id):
        return jsonify({"error": "forbidden"}), 403

    db.session.delete(ticket)
    db.session.commit()
    return jsonify({"msg": "ticket deleted"}), 200