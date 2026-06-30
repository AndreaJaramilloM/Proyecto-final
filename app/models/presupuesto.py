from datetime import datetime
from app import db


class Presupuesto(db.Model):
    __tablename__ = "presupuesto"

    id_presupuesto = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    id_usuario = db.Column(
        db.Integer,
        db.ForeignKey("usuario.id_usuario", ondelete="CASCADE"),
        nullable=False
    )

    id_categoria = db.Column(
        db.Integer,
        db.ForeignKey("categoria.id_categoria", ondelete="CASCADE"),
        nullable=False
    )

    monto_limite = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    mes = db.Column(
        db.String(20),
        nullable=False
    )

    anio = db.Column(
        db.Integer,
        nullable=False
    )

    creado_en = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    alertas = db.relationship(
        "AlertaPresupuesto",
        backref="presupuesto",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (
            f"<Presupuesto {self.mes}-{self.anio}>"
        )