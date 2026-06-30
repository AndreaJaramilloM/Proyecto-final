from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


class Usuario(db.Model):
    __tablename__ = "usuario"

    id_usuario = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    nombre = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    fecha_registro = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    transacciones = db.relationship(
        "Transaccion",
        backref="usuario",
        lazy=True,
        cascade="all, delete"
    )

    presupuestos = db.relationship(
        "Presupuesto",
        backref="usuario",
        lazy=True,
        cascade="all, delete"
    )

    def set_password(self, password):
        self.password = generate_password_hash(password)

    def verificar_password(self, password):
        return check_password_hash(self.password, password)

    def __repr__(self):
        return f"<Usuario {self.nombre}>"
