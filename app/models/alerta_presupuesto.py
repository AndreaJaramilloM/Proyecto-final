from datetime import datetime
from app import db


class AlertaPresupuesto(db.Model):
    __tablename__ = "alerta_presupuesto"

    id_alerta = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    id_presupuesto = db.Column(
        db.Integer,
        db.ForeignKey(
            "presupuesto.id_presupuesto",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    porcentaje = db.Column(
        db.Integer
    )

    mensaje = db.Column(
        db.String(255)
    )

    leida = db.Column(
        db.Boolean,
        default=False
    )

    fecha_creacion = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return (
            f"<Alerta {self.porcentaje}%>"
        )