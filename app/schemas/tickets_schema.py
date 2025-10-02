from marshmallow import Schema, fields, validate


# user ticket schema
class TicketSchema(Schema):
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1))
    description = fields.Str()
    priority = fields.Str(validate=validate.OneOf(["low", "medium", "high"]))
    status = fields.Str(validate=validate.OneOf(["closed", "in_progress", "open"]))
    created_at = fields.DateTime(dump_only=True)


# user qury schema ( for filter )
class TicketQuerySchema(Schema):
    status = fields.Str(validate=validate.OneOf(["open", "in_progress", "closed"]))
    priority = fields.Str(validate=validate.OneOf(["low", "medium", "high"]))
