from datetime import datetime
from app import db


class Transaccion(db.Model):
    __tablename__ = "transaccion"

    id_transaccion = db.Column(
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

    tipo = db.Column(
        db.Enum("Ingreso", "Gasto"),
        nullable=False
    )

    monto = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    descripcion = db.Column(
        db.String(255)
    )

    fecha = db.Column(
        db.Date,
        nullable=False
    )

    metodo_pago = db.Column(
        db.String(50)
    )

    creado_en = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return (
            f"<Transaccion {self.id_transaccion} "
            f"{self.tipo} ${self.monto}>"
        )