from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)
from app import db
from app.models.usuario import Usuario
from app.models.categoria import Categoria
from app.models.transaccion import Transaccion
from app.models.presupuesto import Presupuesto
from app.models.alerta_presupuesto import AlertaPresupuesto
from sqlalchemy import func
from datetime import datetime
from app.gemini import analizar_gastos
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session, Response  # ← agrega Response
)

main = Blueprint("main", __name__)


# ==========================================================
# INICIO
# ==========================================================
@main.route("/")
def inicio():
    if "usuario_id" in session:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("main.login"))


# ==========================================================
# LOGIN
# ==========================================================
@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        usuario = Usuario.query.filter_by(email=email).first()

        if usuario and usuario.verificar_password(password):
            session["usuario_id"] = usuario.id_usuario
            session["usuario_nombre"] = usuario.nombre

            flash(f"Bienvenido {usuario.nombre}", "success")
            return redirect(url_for("main.dashboard"))

        flash("Correo o contraseña incorrectos.", "danger")

    return render_template("login.html")


# ==========================================================
# REGISTRO
# ==========================================================
@main.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre")
        email = request.form.get("email")
        password = request.form.get("password")

        existe = Usuario.query.filter_by(email=email).first()

        if existe:
            flash("El correo ya se encuentra registrado.", "warning")
            return redirect(url_for("main.registro"))

        nuevo = Usuario(nombre=nombre, email=email)
        nuevo.set_password(password)

        db.session.add(nuevo)
        db.session.commit()

        flash("Usuario registrado correctamente.", "success")
        return redirect(url_for("main.login"))

    return render_template("registro.html")


# ==========================================================
# CERRAR SESIÓN
# ==========================================================
@main.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for("main.login"))


# ==========================================================
# DASHBOARD
# ==========================================================
@main.route("/dashboard")
def dashboard():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    usuario_id = session["usuario_id"]

    ingresos = db.session.query(func.sum(Transaccion.monto)).filter(
        Transaccion.id_usuario == usuario_id,
        Transaccion.tipo == "Ingreso"
    ).scalar() or 0

    gastos = db.session.query(func.sum(Transaccion.monto)).filter(
        Transaccion.id_usuario == usuario_id,
        Transaccion.tipo == "Gasto"
    ).scalar() or 0

    balance = ingresos - gastos

    ultimas = (
        Transaccion.query
        .filter_by(id_usuario=usuario_id)
        .order_by(Transaccion.fecha.desc())
        .limit(5)
        .all()
    )

    categorias = Categoria.query.count()

    # DATOS PARA GRÁFICO DE BARRAS Y PASTEL
    datos_categoria = (
        db.session.query(Categoria.nombre, func.sum(Transaccion.monto))
        .join(Transaccion, Categoria.id_categoria == Transaccion.id_categoria)
        .filter(Transaccion.id_usuario == usuario_id, Transaccion.tipo == "Gasto")
        .group_by(Categoria.nombre)
        .all()
    )

    labels_categoria = [d[0] for d in datos_categoria]
    valores_categoria = [float(d[1]) for d in datos_categoria]

    # DATOS PARA GRÁFICO DE LÍNEAS
    datos_mes = (
        db.session.query(func.month(Transaccion.fecha), func.sum(Transaccion.monto))
        .filter(Transaccion.id_usuario == usuario_id, Transaccion.tipo == "Gasto")
        .group_by(func.month(Transaccion.fecha))
        .all()
    )

    meses = [str(d[0]) for d in datos_mes]
    gastos_mes = [float(d[1]) for d in datos_mes]

    return render_template(
        "dashboard.html",
        ingresos=float(ingresos),
        gastos=float(gastos),
        balance=float(balance),
        categorias=categorias,
        ultimas=ultimas,
        labels_categoria=labels_categoria,
        valores_categoria=valores_categoria,
        meses=meses,
        gastos_mes=gastos_mes
    )


# ==========================================================
# CATEGORÍAS
# ==========================================================
@main.route("/categorias")
def categorias():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    lista = Categoria.query.order_by(Categoria.nombre.asc()).all()
    return render_template("categorias.html", categorias=lista)


# ==========================================================
# NUEVA CATEGORÍA
# ==========================================================
@main.route("/categorias/nueva", methods=["GET", "POST"])
def nueva_categoria():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    if request.method == "POST":
        nombre = request.form.get("nombre")
        tipo = request.form.get("tipo")
        descripcion = request.form.get("descripcion")
        color = request.form.get("color")
        icono = request.form.get("icono")

        categoria = Categoria(
            nombre=nombre,
            tipo=tipo,
            descripcion=descripcion,
            color=color,
            icono=icono
        )

        db.session.add(categoria)
        db.session.commit()

        flash("Categoría registrada correctamente.", "success")
        return redirect(url_for("main.categorias"))

    return render_template("categoria_form.html")


# ==========================================================
# EDITAR CATEGORÍA
# ==========================================================
@main.route("/categorias/editar/<int:id>", methods=["GET", "POST"])
def editar_categoria(id):
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    categoria = Categoria.query.get_or_404(id)

    if request.method == "POST":
        categoria.nombre = request.form.get("nombre")
        categoria.tipo = request.form.get("tipo")
        categoria.descripcion = request.form.get("descripcion")
        categoria.color = request.form.get("color")
        categoria.icono = request.form.get("icono")
        categoria.activo = bool(request.form.get("activo"))

        db.session.commit()

        flash("Categoría actualizada correctamente.", "success")
        return redirect(url_for("main.categorias"))

    return render_template("categoria_form.html", categoria=categoria)


# ==========================================================
# ELIMINAR CATEGORÍA
# ==========================================================
@main.route("/categorias/eliminar/<int:id>")
def eliminar_categoria(id):
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    categoria = Categoria.query.get_or_404(id)
    db.session.delete(categoria)
    db.session.commit()

    flash("Categoría eliminada.", "success")
    return redirect(url_for("main.categorias"))


# ==========================================================
# TRANSACCIONES
# ==========================================================
@main.route("/transacciones")
def transacciones():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    usuario_id = session["usuario_id"]
    lista = (
        Transaccion.query
        .filter_by(id_usuario=usuario_id)
        .order_by(Transaccion.fecha.desc(), Transaccion.id_transaccion.desc())
        .all()
    )

    return render_template("transacciones.html", transacciones=lista)


# ==========================================================
# NUEVA TRANSACCIÓN
# ==========================================================
@main.route("/transacciones/nueva", methods=["GET", "POST"])
def nueva_transaccion():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    categorias = Categoria.query.filter_by(activo=True).all()

    if request.method == "POST":
        nueva = Transaccion(
            id_usuario=session["usuario_id"],
            id_categoria=request.form.get("id_categoria"),
            tipo=request.form.get("tipo"),
            monto=request.form.get("monto"),
            descripcion=request.form.get("descripcion"),
            fecha=datetime.strptime(request.form.get("fecha"), "%Y-%m-%d").date(),
            metodo_pago=request.form.get("metodo_pago")
        )

        db.session.add(nueva)
        db.session.commit()

        # ===========================
        # VALIDAR PRESUPUESTO
        # ===========================

        presupuesto = Presupuesto.query.filter_by(
            id_usuario=session["usuario_id"],
            id_categoria=nueva.id_categoria
        ).first()

        if presupuesto and nueva.tipo == "Gasto":

            total_gastado = (
                db.session.query(func.sum(Transaccion.monto))
                .filter(
                    Transaccion.id_usuario == session["usuario_id"],
                    Transaccion.id_categoria == nueva.id_categoria,
                    Transaccion.tipo == "Gasto"
                )
                .scalar() or 0
            )

            porcentaje = (
                float(total_gastado)
                / float(presupuesto.monto_limite)
            ) * 100

            if porcentaje >= 100:

                flash(
                    f"⚠ Has superado el presupuesto de {presupuesto.categoria.nombre}.",
                    "danger"
                )

            elif porcentaje >= 80:

                flash(
                    f"⚠ Has consumido el {porcentaje:.0f}% del presupuesto.",
                    "warning"
                )

        flash("Transacción registrada correctamente.", "success")

        return redirect(url_for("main.transacciones"))

    return render_template(
        "transaccion_form.html",
        categorias=categorias
    )
# ==========================================================
# EDITAR TRANSACCIÓN
# ==========================================================
@main.route("/transacciones/editar/<int:id>", methods=["GET", "POST"])
def editar_transaccion(id):
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    transaccion = Transaccion.query.get_or_404(id)
    categorias = Categoria.query.filter_by(activo=True).all()

    if request.method == "POST":
        transaccion.id_categoria = request.form.get("id_categoria")
        transaccion.tipo = request.form.get("tipo")
        transaccion.monto = request.form.get("monto")
        transaccion.descripcion = request.form.get("descripcion")
        transaccion.fecha = datetime.strptime(request.form.get("fecha"), "%Y-%m-%d").date()
        transaccion.metodo_pago = request.form.get("metodo_pago")

        db.session.commit()

        flash("Transacción actualizada correctamente.", "success")
        return redirect(url_for("main.transacciones"))

    return render_template("transaccion_form.html", categorias=categorias, transaccion=transaccion)


# ==========================================================
# ELIMINAR TRANSACCIÓN
# ==========================================================
@main.route("/transacciones/eliminar/<int:id>")
def eliminar_transaccion(id):
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    transaccion = Transaccion.query.get_or_404(id)
    db.session.delete(transaccion)
    db.session.commit()

    flash("Transacción eliminada correctamente.", "success")
    return redirect(url_for("main.transacciones"))


# ==========================================================
# PRESUPUESTOS
# ==========================================================
@main.route("/presupuestos")
def presupuestos():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    usuario_id = session["usuario_id"]
    lista = (
        Presupuesto.query
        .filter_by(id_usuario=usuario_id)
        .order_by(Presupuesto.anio.desc(), Presupuesto.mes.asc())
        .all()
    )

    return render_template("presupuestos.html", presupuestos=lista)


# ==========================================================
# NUEVO PRESUPUESTO
# ==========================================================
@main.route("/presupuestos/nuevo", methods=["GET", "POST"])
def nuevo_presupuesto():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    categorias = Categoria.query.filter_by(tipo="Gasto", activo=True).all()

    if request.method == "POST":
        presupuesto = Presupuesto(
            id_usuario=session["usuario_id"],
            id_categoria=request.form.get("id_categoria"),
            monto_limite=request.form.get("monto_limite"),
            mes=request.form.get("mes"),
            anio=request.form.get("anio")
        )

        db.session.add(presupuesto)
        db.session.commit()

        flash("Presupuesto registrado correctamente.", "success")
        return redirect(url_for("main.presupuestos"))

    return render_template("presupuesto_form.html", categorias=categorias)


# ==========================================================
# EDITAR PRESUPUESTO
# ==========================================================
@main.route("/presupuestos/editar/<int:id>", methods=["GET", "POST"])
def editar_presupuesto(id):
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    presupuesto = Presupuesto.query.get_or_404(id)
    categorias = Categoria.query.filter_by(tipo="Gasto", activo=True).all()

    if request.method == "POST":
        presupuesto.id_categoria = request.form.get("id_categoria")
        presupuesto.monto_limite = request.form.get("monto_limite")
        presupuesto.mes = request.form.get("mes")
        presupuesto.anio = request.form.get("anio")

        db.session.commit()

        flash("Presupuesto actualizado correctamente.", "success")
        return redirect(url_for("main.presupuestos"))

    return render_template("presupuesto_form.html", presupuesto=presupuesto, categorias=categorias)


# ==========================================================
# ELIMINAR PRESUPUESTO
# ==========================================================
@main.route("/presupuestos/eliminar/<int:id>")
def eliminar_presupuesto(id):
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    presupuesto = Presupuesto.query.get_or_404(id)
    db.session.delete(presupuesto)
    db.session.commit()

    flash("Presupuesto eliminado correctamente.", "success")
    return redirect(url_for("main.presupuestos"))

# ==========================================================
# REPORTES
# ==========================================================

@main.route("/reportes", methods=["GET", "POST"])
def reportes():

    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    usuario_id = session["usuario_id"]

    categorias = Categoria.query.order_by(Categoria.nombre).all()

    consulta = (
        Transaccion.query
        .filter_by(id_usuario=usuario_id)
    )

    fecha_inicio = None
    fecha_fin = None
    categoria_id = None
    tipo = None

    if request.method == "POST":

        fecha_inicio = request.form.get("fecha_inicio")
        fecha_fin = request.form.get("fecha_fin")
        categoria_id = request.form.get("categoria")
        tipo = request.form.get("tipo")

        if fecha_inicio:
            consulta = consulta.filter(
                Transaccion.fecha >= fecha_inicio
            )

        if fecha_fin:
            consulta = consulta.filter(
                Transaccion.fecha <= fecha_fin
            )

        if categoria_id:
            consulta = consulta.filter(
                Transaccion.id_categoria == categoria_id
            )

        if tipo:
            consulta = consulta.filter(
                Transaccion.tipo == tipo
            )

    transacciones = (
        consulta
        .order_by(Transaccion.fecha.desc())
        .all()
    )

    total_ingresos = sum(
        t.monto
        for t in transacciones
        if t.tipo == "Ingreso"
    )

    total_gastos = sum(
        t.monto
        for t in transacciones
        if t.tipo == "Gasto"
    )

    return render_template(

        "reportes.html",

        categorias=categorias,

        transacciones=transacciones,

        total_ingresos=total_ingresos,

        total_gastos=total_gastos,

        fecha_inicio=fecha_inicio,

        fecha_fin=fecha_fin,

        categoria_id=categoria_id,

        tipo=tipo

    )
# ==========================================================
# GEMINI IA
# ==========================================================

@main.route("/gemini", methods=["GET", "POST"])
def gemini():

    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    resultado = None

    if request.method == "POST":

        usuario = session["usuario_id"]

        ingresos = (
            db.session.query(func.sum(Transaccion.monto))
            .filter(
                Transaccion.id_usuario == usuario,
                Transaccion.tipo == "Ingreso"
            )
            .scalar() or 0
        )

        gastos = (
            db.session.query(func.sum(Transaccion.monto))
            .filter(
                Transaccion.id_usuario == usuario,
                Transaccion.tipo == "Gasto"
            )
            .scalar() or 0
        )

        presupuesto = (
            db.session.query(func.sum(Presupuesto.monto_limite))
            .filter(
                Presupuesto.id_usuario == usuario
            )
            .scalar() or 0
        )

        prompt = f"""
Eres un asesor financiero profesional.

Analiza la siguiente información.

Ingresos:
${ingresos}

Gastos:
${gastos}

Presupuesto:
${presupuesto}

Responde utilizando títulos claros y sin símbolos Markdown.

Genera exactamente estas secciones:

Resumen financiero

Riesgos detectados

Recomendaciones

Consejos para ahorrar

Conclusión

Redacta todo en español de manera profesional.
"""

        resultado = analizar_gastos(prompt)

    return render_template(
        "gemini.html",
        resultado=resultado
    )


# ==========================================================
# EXPORTAR TRANSACCIONES A CSV
# ==========================================================
@main.route("/exportar-csv")
def exportar_csv():
    if "usuario_id" not in session:
        return redirect(url_for("main.login"))

    usuario_id = session["usuario_id"]

    transacciones = (
        Transaccion.query
        .filter_by(id_usuario=usuario_id)
        .order_by(Transaccion.fecha.desc())
        .all()
    )

    # Construir el CSV completo en memoria DENTRO de la sesión
    lineas = ["Fecha,Tipo,Categoría,Descripción,Método de Pago,Monto\n"]
    for t in transacciones:
        fila = (
            f"{t.fecha},"
            f"{t.tipo},"
            f"{t.categoria.nombre},"
            f'"{t.descripcion or ""}",'
            f"{t.metodo_pago or ''},"
            f"{t.monto}\n"
        )
        lineas.append(fila)

    contenido = "".join(lineas)
    nombre_archivo = f"transacciones_{session['usuario_nombre'].replace(' ', '_')}.csv"

    return Response(
        contenido,
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename={nombre_archivo}"
        }
    )