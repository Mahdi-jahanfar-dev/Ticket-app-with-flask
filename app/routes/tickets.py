from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Ticket

tickets_bp = Blueprint("tickets", __name__)

VALID_PRIORITIES = {"low", "medium", "high"}
VALID_STATUSES = {"open", "in_progress", "closed"}

@tickets_bp.route("/create", methods=["POST"])
@jwt_required()
def create_ticket():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    title = data.get("title")
    description = data.get("description", "")
    priority = (data.get("priority") or "medium").lower()
    
    if not title:
        return jsonify({"error": "title is required"}), 400
    if priority not in VALID_PRIORITIES:
        return jsonify({"error": f"priority must be one of {list(VALID_PRIORITIES)}"}), 400

    ticket = Ticket(
        title=title,
        description=description,
        priority=priority,
        status="open",
        owner_id=user_id
    )
    db.session.add(ticket)
    db.session.commit()

    return jsonify({
        "id": ticket.id,
        "title": ticket.title,
        "description": ticket.description,
        "priority": ticket.priority,
        "status": ticket.status,
        "created_at": ticket.created_at.isoformat()
    }), 201

@tickets_bp.route("/list", methods=["GET"])
@jwt_required()
def list_tickets():
    user_id = get_jwt_identity()
    status = request.args.get("status")
    priority = request.args.get("priority")

    q = Ticket.query.filter_by(owner_id=user_id)
    if status:
        if status not in VALID_STATUSES:
            return jsonify({"error": f"status must be one of {list(VALID_STATUSES)}"}), 400
        q = q.filter_by(status=status)
    if priority:
        if priority not in VALID_PRIORITIES:
            return jsonify({"error": f"priority must be one of {list(VALID_PRIORITIES)}"}), 400
        q = q.filter_by(priority=priority)

    tickets = q.order_by(Ticket.created_at.desc()).all()
    result = []
    for t in tickets:
        result.append({
            "id": t.id,
            "title": t.title,
            "description": t.description,
            "priority": t.priority,
            "status": t.status,
            "created_at": t.created_at.isoformat(),
            "updated_at": t.updated_at.isoformat() if t.updated_at else None
            
        })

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

    data = request.get_json() or {}
    if "title" in data:
        ticket.title = data["title"]
    if "description" in data:
        ticket.description = data["description"]
    if "priority" in data:
        p = data["priority"].lower()
        if p not in VALID_PRIORITIES:
            return jsonify({"error": f"priority must be one of {list(VALID_PRIORITIES)}"}), 400
        ticket.priority = p
    if "status" in data:
        s = data["status"]
        if s not in VALID_STATUSES:
            return jsonify({"error": f"status must be one of {list(VALID_STATUSES)}"}), 400
        ticket.status = s

    db.session.commit()
    return jsonify({"msg": "ticket updated"}), 200
