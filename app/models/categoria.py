from app import db


class Categoria(db.Model):
    __tablename__ = "categoria"

    id_categoria = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    nombre = db.Column(
        db.String(100),
        nullable=False
    )

    tipo = db.Column(
        db.Enum("Ingreso", "Gasto"),
        nullable=False
    )

    descripcion = db.Column(
        db.String(255)
    )

    color = db.Column(
        db.String(20),
        default="#2563EB"
    )

    icono = db.Column(
        db.String(50),
        default="bi-wallet2"
    )

    activo = db.Column(
        db.Boolean,
        default=True
    )

    transacciones = db.relationship(
        "Transaccion",
        backref="categoria",
        lazy=True,
        cascade="all, delete"
    )

    presupuestos = db.relationship(
        "Presupuesto",
        backref="categoria",
        lazy=True,
        cascade="all, delete"
    )

    def __repr__(self):
        return f"<Categoria {self.nombre}>"