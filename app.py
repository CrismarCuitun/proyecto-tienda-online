import uuid
from flask import Flask, request, session, render_template, redirect, url_for, flash
from mysql.connector import Error
from werkzeug.security import check_password_hash, generate_password_hash
from config import obtener_conexion

app = Flask(
    __name__,
    template_folder="view",
    static_folder="view/static"
)
app.secret_key = "cambia_esta_clave_secreta_por_una_segura"  # Necesaria para usar session


def _es_admin():
    rol = (session.get("user_rol") or "").strip().lower()
    return bool(session.get("user_id")) and rol in ("admin", "administrador")


def _es_solo_cliente():
    rol = (session.get("user_rol") or "").strip().lower()
    return bool(session.get("user_id")) and rol not in ("admin", "administrador")


def _agrupar_productos_por_categoria(filas):
    agrupado = {}
    for fila in filas:
        cat_id = fila.get("id_categoria") or "SIN_CAT"
        cat_nombre = fila.get("nombre_categoria") or "Sin categoría"
        cat_desc = fila.get("descripcion_categoria") or ""

        if cat_id not in agrupado:
            agrupado[cat_id] = {
                "id_categoria": cat_id,
                "nombre_categoria": cat_nombre,
                "descripcion_categoria": cat_desc,
                "productos": {},
            }

        prod_id = fila["id_producto"]
        productos_cat = agrupado[cat_id]["productos"]

        if prod_id not in productos_cat:
            productos_cat[prod_id] = {
                "id_producto": prod_id,
                "nombre": fila["nombre"],
                "descripcion": fila["descripcion"],
                "precio": fila["precio"],
                "stock": fila["stock"],
                "id_categoria": fila.get("prod_categoria") or fila.get("id_categoria"),
                "tallas": [],
                "colores": [],
            }

        talla = (fila.get("talla") or "").strip()
        color = (fila.get("color") or "").strip()
        if talla and talla not in productos_cat[prod_id]["tallas"]:
            productos_cat[prod_id]["tallas"].append(talla)
        if color and color not in productos_cat[prod_id]["colores"]:
            productos_cat[prod_id]["colores"].append(color)

    return [
        {
            "id_categoria": cat["id_categoria"],
            "nombre_categoria": cat["nombre_categoria"],
            "descripcion_categoria": cat["descripcion_categoria"],
            "productos": list(cat["productos"].values()),
        }
        for cat in agrupado.values()
    ]


@app.route("/", methods=["GET"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    data = request.get_json(silent=True) or request.form
    correo = (data.get("correo") or data.get("email") or "").strip()
    password = data.get("password") or data.get("contrasena") or ""

    if not correo or not password:
        flash("Debes ingresar tu correo y contraseña.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT id_cliente, nombre_apellido, email, password, telefono, direccion, fecha_registro, rol, activo, creado_en
            FROM cliente
            WHERE email = %s
            LIMIT 1
        """
        cursor.execute(query, (correo,))
        cliente = cursor.fetchone()

        if not cliente:
            flash("Credenciales inválidas.", "error")
            return redirect(url_for("login"))

        if cliente.get("activo") == 0:
            flash("Esta cuenta está inactiva.", "error")
            return redirect(url_for("login"))

        password_bd = cliente.get("password") or ""
        try:
            password_valida = check_password_hash(password_bd, password) or (password == password_bd)
        except ValueError:
            password_valida = (password == password_bd)

        if not password_valida:
            flash("Credenciales inválidas.", "error")
            return redirect(url_for("login"))

        session.clear()
        session["user_id"] = cliente["id_cliente"]
        session["user_rol"] = cliente["rol"]
        session["user_nombre"] = cliente["nombre_apellido"]

        rol_usuario = (cliente.get("rol") or "").strip().lower()
        if rol_usuario in ("admin", "administrador"):
            return redirect(url_for("admin_panel"))
        return redirect(url_for("cliente_inicio"))

    except Error as e:
        flash(f"Error en la consulta a MySQL: {e}", "error")
        return redirect(url_for("login"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/recuperar-password", methods=["GET", "POST"])
def recuperar_password():
    if request.method == "GET":
        return render_template("recuperar_password.html")

    correo = (
        request.form.get("correo")
        or request.form.get("email")
        or ""
    ).strip()
    nueva_password = request.form.get("nueva_password") or ""
    confirmar_password = request.form.get("confirmar_password") or ""

    if not correo or not nueva_password or not confirmar_password:
        flash("Completa el correo, la nueva contraseña y su confirmación.", "error")
        return redirect(url_for("recuperar_password"))

    if nueva_password != confirmar_password:
        flash("Las contraseñas no coinciden.", "error")
        return redirect(url_for("recuperar_password"))

    if len(nueva_password) < 4:
        flash("La contraseña debe tener al menos 4 caracteres.", "error")
        return redirect(url_for("recuperar_password"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id_cliente, nombre_apellido, rol, activo
            FROM cliente
            WHERE email = %s
            LIMIT 1
            """,
            (correo,),
        )
        cuenta = cursor.fetchone()

        if not cuenta:
            flash("No existe una cuenta registrada con ese correo.", "error")
            return redirect(url_for("recuperar_password"))

        if cuenta.get("activo") == 0:
            flash("Esta cuenta está inactiva. Contacta al administrador.", "error")
            return redirect(url_for("recuperar_password"))

        password_hasheada = generate_password_hash(nueva_password)
        cursor.execute(
            "UPDATE cliente SET password = %s WHERE id_cliente = %s",
            (password_hasheada, cuenta["id_cliente"]),
        )
        conn.commit()

        flash("Contraseña actualizada correctamente. Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error al actualizar la contraseña: {e}", "error")
        return redirect(url_for("recuperar_password"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "GET":
        return render_template("registro.html")

    nombre = (
        request.form.get("nombre_apellido")
        or request.form.get("nombre")
        or ""
    ).strip()
    correo = (
        request.form.get("email")
        or request.form.get("correo")
        or ""
    ).strip()
    password = (
        request.form.get("password")
        or request.form.get("contrasena")
        or ""
    )
    telefono = (request.form.get("telefono") or "").strip()
    direccion = (request.form.get("direccion") or "").strip()

    if not nombre or not correo or not password:
        flash("Debes completar nombre, correo y contraseña.", "error")
        return redirect(url_for("registro"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT id_cliente FROM cliente WHERE email = %s LIMIT 1",
            (correo,),
        )
        if cursor.fetchone():
            flash("Ese correo ya está registrado. Inicia sesión.", "error")
            return redirect(url_for("login"))

        id_cliente = "C_" + uuid.uuid4().hex[:8].upper()
        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            INSERT INTO cliente (
                id_cliente, nombre_apellido, email, password,
                telefono, direccion, fecha_registro, rol, activo
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE(), %s, %s)
            """,
            (
                id_cliente,
                nombre,
                correo,
                password_hash,
                telefono or None,
                direccion or None,
                "cliente",
                1,
            ),
        )
        conn.commit()

        flash("¡Cuenta creada con éxito! Ya puedes iniciar sesión.", "success")
        return redirect(url_for("login"))

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error al registrar en la tabla cliente: {e}", "error")
        return redirect(url_for("registro"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/cliente/inicio")
def cliente_inicio():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return render_template("cliente/inicio.html")


@app.route("/admin/panel")
def admin_panel():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    stats = {
        "total_productos": 0,
        "total_categorias": 0,
        "total_tyc": 0,
        "total_ventas": 0,
        "total_pagos": 0,
        "total_clientes": 0,
    }
    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        consultas = {
            "total_productos": "SELECT COUNT(*) AS total FROM producto",
            "total_categorias": "SELECT COUNT(*) AS total FROM categoria",
            "total_tyc": "SELECT COUNT(*) AS total FROM tyc",
            "total_ventas": "SELECT COUNT(*) AS total FROM ventas",
            "total_pagos": "SELECT COUNT(*) AS total FROM pagos",
            "total_clientes": "SELECT COUNT(*) AS total FROM cliente",
        }
        for clave, sql in consultas.items():
            cursor.execute(sql)
            stats[clave] = (cursor.fetchone() or {}).get("total", 0)
    except Error as e:
        flash(f"Error al cargar estadísticas: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return render_template("admin/panel.html", stats=stats)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/catalogo")
@app.route("/catalogo/<id_categoria>")
def catalogo(id_categoria=None):
    secciones_categorias = []
    categorias_disponibles = []
    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id_categoria, nombre_categoria, descripcion_categoria
            FROM categoria
            ORDER BY id_categoria ASC
            """
        )
        categorias_disponibles = cursor.fetchall()

        sql = """
            SELECT
                c.id_categoria,
                c.nombre_categoria,
                c.descripcion_categoria,
                p.id_producto,
                p.nombre,
                p.descripcion,
                p.precio,
                p.stock,
                t.talla,
                t.color
            FROM producto p
            LEFT JOIN categoria c ON p.id_categoria = c.id_categoria
            LEFT JOIN tyc t ON t.id_producto = p.id_producto
        """
        params = ()
        if id_categoria:
            sql += " WHERE p.id_categoria = %s"
            params = (id_categoria.strip(),)

        sql += " ORDER BY c.id_categoria ASC, p.id_producto ASC, t.id_TyC ASC"
        cursor.execute(sql, params)
        filas = cursor.fetchall()
        secciones_categorias = _agrupar_productos_por_categoria(filas)

        for seccion in secciones_categorias:
            for prod in seccion.get("productos", []):
                prod["imagenes"] = _obtener_imagenes_catalogo(prod["id_producto"])

    except Error as e:
        flash(f"No se pudieron cargar los productos: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return render_template(
        "catalogo.html",
        secciones_categorias=secciones_categorias,
        categorias_disponibles=categorias_disponibles,
        categoria_activa=id_categoria,
        es_admin=_es_admin(),
    )

@app.route("/carrito/agregar/<id_producto>", methods=["POST"])
def agregar_carrito(id_producto):
    if not session.get("user_id"):
        flash("Debes iniciar sesión para agregar productos.", "error")
        return redirect(url_for("login"))

    if not _es_solo_cliente():
        flash("Los administradores no pueden realizar compras.", "error")
        return redirect(url_for("admin_panel"))

    id_limpio = str(id_producto).strip()
    talla_sel = (request.form.get("talla") or "").strip()
    color_sel = (request.form.get("color") or "").strip()

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                p.id_producto,
                p.nombre,
                p.precio,
                p.stock,
                p.id_categoria,
                t.talla,
                t.color
            FROM producto p
            LEFT JOIN tyc t ON t.id_producto = p.id_producto
            WHERE p.id_producto = %s
            LIMIT 1
            """,
            (id_limpio,),
        )
        prod = cursor.fetchone()
        if not prod:
            flash("El producto no existe.", "error")
            return redirect(url_for("catalogo"))

        if prod["stock"] is not None and prod["stock"] <= 0:
            flash("No hay stock disponible para este producto.", "error")
            return redirect(url_for("catalogo"))

        # Si el formulario no envió talla o color, toma el valor por defecto de tyc
        if not talla_sel and prod.get("id_categoria") == "M_01":
            talla_bd = (prod.get("talla") or "").strip()
            if talla_bd and "," not in talla_bd and talla_bd != "Unitalla":
                talla_sel = talla_bd

        if not color_sel:
            color_bd = (prod.get("color") or "").strip()
            if color_bd and "," not in color_bd:
                color_sel = color_bd

        carrito = session.get("carrito", {})
        item_actual = carrito.get(id_limpio)

        if isinstance(item_actual, dict):
            cant_actual = int(item_actual.get("cantidad", 0))
            nueva_cant = cant_actual + 1
            if prod["stock"] is not None and nueva_cant > prod["stock"]:
                flash(f"Solo hay {prod['stock']} unidades disponibles de {prod['nombre']}.", "error")
                return redirect(url_for("catalogo"))

            carrito[id_limpio] = {
                "cantidad": nueva_cant,
                "talla": talla_sel or item_actual.get("talla", ""),
                "color": color_sel or item_actual.get("color", ""),
            }
        else:
            cant_actual = int(item_actual or 0)
            nueva_cant = cant_actual + 1
            if prod["stock"] is not None and nueva_cant > prod["stock"]:
                flash(f"Solo hay {prod['stock']} unidades disponibles de {prod['nombre']}.", "error")
                return redirect(url_for("catalogo"))

            carrito[id_limpio] = {
                "cantidad": nueva_cant,
                "talla": talla_sel,
                "color": color_sel,
            }

        session["carrito"] = carrito
        session.modified = True
        flash(f"Se agregó '{prod['nombre']}' al carrito.", "success")
    except Error as e:
        flash(f"Error al verificar producto: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return redirect(url_for("catalogo"))


@app.route("/carrito")
def ver_carrito():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if not _es_solo_cliente():
        flash("El carrito es exclusivo para clientes.", "error")
        return redirect(url_for("admin_panel"))

    carrito = session.get("carrito", {})
    items = []
    total = 0.0

    if carrito:
        conn = None
        cursor = None
        try:
            conn = obtener_conexion()
            cursor = conn.cursor(dictionary=True)
            for id_prod, detalle in carrito.items():
                # Soporta tanto `carrito[id_prod] = cantidad` como un dict con talla/color/cantidad
                if isinstance(detalle, dict):
                    cantidad = int(detalle.get("cantidad", 1))
                    talla_elegida = (detalle.get("talla") or "").strip()
                    color_elegido = (detalle.get("color") or "").strip()
                else:
                    cantidad = int(detalle)
                    talla_elegida = ""
                    color_elegido = ""

                cursor.execute(
                    """
                    SELECT
                        p.id_producto,
                        p.nombre,
                        p.descripcion,
                        p.precio,
                        p.stock,
                        p.id_categoria,
                        t.talla,
                        t.color
                    FROM producto p
                    LEFT JOIN tyc t ON t.id_producto = p.id_producto
                    WHERE p.id_producto = %s
                    LIMIT 1
                    """,
                    (id_prod,),
                )
                prod = cursor.fetchone()
                if prod:
                    subtotal = float(prod["precio"]) * cantidad
                    total += subtotal

                    talla_final = talla_elegida or (prod.get("talla") or "")
                    color_final = color_elegido or (prod.get("color") or "")

                    items.append({
                        "id_producto": prod["id_producto"],
                        "nombre": prod["nombre"],
                        "descripcion": prod["descripcion"],
                        "id_categoria": prod.get("id_categoria") or "",
                        "talla": talla_final,
                        "color": color_final,
                        "imagen": f"{prod['id_producto'].lower()}.jpg",
                        "precio": float(prod["precio"]),
                        "cantidad": cantidad,
                        "subtotal": subtotal,
                    })
        except Error as e:
            flash(f"Error al cargar el carrito: {e}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn and conn.is_connected():
                conn.close()

    return render_template("cliente/carrito.html", items=items, total=total)


@app.route("/carrito/quitar/<id_producto>", methods=["POST"])
def quitar_carrito(id_producto):
    carrito = session.get("carrito", {})
    carrito.pop(str(id_producto).strip(), None)
    session["carrito"] = carrito
    flash("Producto eliminado del carrito.", "success")
    return redirect(url_for("ver_carrito"))


@app.route("/carrito/comprar", methods=["POST"])
def finalizar_compra():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if not _es_solo_cliente():
        flash("Los administradores no pueden realizar compras.", "error")
        return redirect(url_for("admin_panel"))

    carrito = session.get("carrito", {})
    if not carrito:
        flash("Tu carrito está vacío.", "error")
        return redirect(url_for("ver_carrito"))

    metodo_pago = (request.form.get("metodo_pago") or "Tarjeta").strip()
    estado_pago = "Pagado" if metodo_pago in ("Tarjeta", "PayPal") else "Pendiente"
    id_cliente = str(session["user_id"])

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        total_compra = 0.0
        productos_a_descontar = []

        for id_prod, detalle in carrito.items():
            if isinstance(detalle, dict):
                cantidad = int(detalle.get("cantidad", 1))
            else:
                cantidad = int(detalle)

            cursor.execute(
                "SELECT id_producto, nombre, precio, stock FROM producto WHERE id_producto = %s FOR UPDATE",
                (id_prod,),
            )
            prod = cursor.fetchone()
            if not prod or prod["stock"] < cantidad:
                conn.rollback()
                flash(f"Stock insuficiente para {prod['nombre'] if prod else id_prod}.", "error")
                return redirect(url_for("ver_carrito"))

            total_compra += float(prod["precio"]) * cantidad
            productos_a_descontar.append((cantidad, id_prod))

        id_pago = "PG" + uuid.uuid4().hex[:8].upper()
        id_venta = "VT" + uuid.uuid4().hex[:8].upper()

        cursor.execute(
            """
            INSERT INTO pagos (idpagos, metodo_pago, estado_pago, fecha_de_pago, cliente_idcliente)
            VALUES (%s, %s, %s, CURDATE(), %s)
            """,
            (id_pago, metodo_pago, estado_pago, id_cliente),
        )

        cursor.execute(
            """
            INSERT INTO ventas (idventas, fecha_pedido, estado_pedido, total, pagos_idpagos)
            VALUES (%s, CURDATE(), %s, %s, %s)
            """,
            (id_venta, "Confirmado", total_compra, id_pago),
        )

        for cantidad, id_prod in productos_a_descontar:
            cursor.execute(
                "UPDATE producto SET stock = stock - %s WHERE id_producto = %s",
                (cantidad, id_prod),
            )

        conn.commit()
        session.pop("carrito", None)
        session["ultimo_pedido"] = {
            "folio": id_venta,
            "id_pago": id_pago,
            "metodo_pago": metodo_pago,
            "estado_pago": estado_pago,
            "total": float(total_compra),
            "referencia": id_venta,
        }
        flash(f"¡Compra realizada! Folio de venta: {id_venta}", "success")
        return redirect(url_for("confirmacion_compra"))

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error al procesar la compra: {e}", "error")
        return redirect(url_for("ver_carrito"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
@app.route("/mis-compras")
def mis_compras():
    if not session.get("user_id"):
        flash("Debes iniciar sesión para ver tu historial de compras.", "error")
        return redirect(url_for("login"))

    id_cliente = str(session["user_id"])
    compras = []
    total_gastado = 0.0
    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                v.idventas,
                v.fecha_pedido,
                v.estado_pedido,
                v.total,
                p.idpagos,
                p.metodo_pago,
                p.estado_pago,
                p.fecha_de_pago
            FROM ventas v
            INNER JOIN pagos p ON v.pagos_idpagos = p.idpagos
            WHERE p.cliente_idcliente = %s
            ORDER BY v.fecha_pedido DESC, v.idventas DESC
            """,
            (id_cliente,),
        )
        compras = cursor.fetchall()
        total_gastado = sum(float(fila.get("total") or 0) for fila in compras)
    except Error as e:
        flash(f"No se pudo cargar tu historial de compras: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return render_template(
        "cliente/mis_compras.html",
        compras=compras,
        total_gastado=total_gastado,
    )


@app.route("/admin/productos", methods=["GET", "POST"])
def admin_productos():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        if request.method == "POST":
            accion = (request.form.get("accion") or "").strip()
            id_prod = (request.form.get("id_producto") or "").strip()

            if accion == "crear":
                nombre = (request.form.get("nombre") or "").strip()
                descripcion = (request.form.get("descripcion") or "").strip()
                precio = float(request.form.get("precio") or 0)
                stock = int(request.form.get("stock") or 0)
                id_categoria = (request.form.get("id_categoria") or "").strip() or None

                if not id_prod or not nombre:
                    flash("ID de producto y nombre son obligatorios.", "error")
                else:
                    cursor.execute(
                        """
                        INSERT INTO producto (id_producto, nombre, descripcion, precio, stock, id_categoria)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (id_prod, nombre, descripcion or None, precio, stock, id_categoria),
                    )
                    conn.commit()
                    flash(f"Producto '{nombre}' guardado.", "success")
            
            elif accion == "actualizar":
                nombre = (request.form.get("nombre") or "").strip()
                precio = float(request.form.get("precio") or 0)
                stock = int(request.form.get("stock") or 0)
                color = (request.form.get("color") or "").strip()
                descripcion = (request.form.get("descripcion") or "").strip()

                if not nombre:
                    flash("El nombre del producto no puede estar vacío.", "error")
                    return redirect(url_for("admin_productos"))

                cursor.execute(
                    "UPDATE producto SET nombre = %s, descripcion = %s, precio = %s, stock = %s WHERE id_producto = %s",
                    (nombre, descripcion or None, precio, stock, id_prod),
                )

                if color:
                    cursor.execute(
                        "UPDATE tyc SET color = %s, stock = %s, total = %s WHERE id_producto = %s",
                        (color, stock, precio, id_prod),
                    )
                else:
                    cursor.execute(
                        "UPDATE tyc SET stock = %s, total = %s WHERE id_producto = %s",
                        (stock, precio, id_prod),
                    )

                conn.commit()
                flash(f"Producto {id_prod} actualizado.", "success")
            elif accion == "eliminar":
                if not id_prod:
                    flash("No se especificó el ID del producto a eliminar.", "error")
                    return redirect(url_for("admin_productos"))

                try:
                    cursor.execute("DELETE FROM tyc WHERE id_producto = %s", (id_prod,))
                    cursor.execute("DELETE FROM producto WHERE id_producto = %s", (id_prod,))
                    conn.commit()
                    flash(f"Producto {id_prod} eliminado.", "success")
                except Error as e:
                    conn.rollback()
                    if getattr(e, "errno", None) == 1451:
                        flash(
                            f"No se puede eliminar {id_prod} porque está registrado en ventas o pedidos existentes.",
                            "error",
                        )
                    else:
                        flash(f"Error al eliminar {id_prod}: {e}", "error")

            return redirect(url_for("admin_productos"))

        cursor.execute(
            """
            SELECT
                c.id_categoria,
                c.nombre_categoria,
                c.descripcion_categoria,
                p.id_producto,
                p.nombre,
                p.descripcion,
                p.precio,
                p.stock,
                p.id_categoria AS prod_categoria,
                t.talla,
                t.color
            FROM producto p
            LEFT JOIN categoria c ON p.id_categoria = c.id_categoria
            LEFT JOIN tyc t ON t.id_producto = p.id_producto
            ORDER BY c.id_categoria ASC, p.id_producto ASC, t.id_TyC ASC
            """
        )
        filas = cursor.fetchall()
        secciones_categorias = _agrupar_productos_por_categoria(filas)

        return render_template(
            "admin/productos.html",
            secciones_categorias=secciones_categorias,
        )

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error en productos: {e}", "error")
        return redirect(url_for("admin_productos"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/admin/ventas", methods=["GET", "POST"])
def admin_ventas():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        if request.method == "POST":
            idventas = (request.form.get("idventas") or "").strip()
            estado_pedido = (request.form.get("estado_pedido") or "Confirmado").strip()
            cursor.execute(
                "UPDATE ventas SET estado_pedido = %s WHERE idventas = %s",
                (estado_pedido, idventas),
            )
            conn.commit()
            flash(f"Estado de la venta {idventas} actualizado a '{estado_pedido}'.", "success")
            return redirect(url_for("admin_ventas"))

        cursor.execute(
            """
            SELECT
                v.idventas,
                v.fecha_pedido,
                v.estado_pedido,
                v.total,
                v.pagos_idpagos,
                p.metodo_pago,
                p.estado_pago,
                p.cliente_idcliente,
                c.nombre_apellido
            FROM ventas v
            LEFT JOIN pagos p ON v.pagos_idpagos = p.idpagos
            LEFT JOIN cliente c ON p.cliente_idcliente = c.id_cliente
            ORDER BY v.fecha_pedido DESC, v.idventas DESC
            """
        )
        ventas = cursor.fetchall()
        return render_template("admin/ventas.html", ventas=ventas)

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error al cargar ventas: {e}", "error")
        return redirect(url_for("admin_ventas"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/admin/clientes")
def admin_clientes():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    clientes = []
    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT id_cliente, nombre_apellido, email, telefono, direccion, fecha_registro, rol, activo
            FROM cliente
            ORDER BY id_cliente ASC
            """
        )
        clientes = cursor.fetchall()
    except Error as e:
        flash(f"Error al cargar clientes: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return render_template("admin/clientes.html", clientes=clientes)


@app.route("/admin/categorias", methods=["GET", "POST"])
def admin_categorias():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        if request.method == "POST":
            accion = (request.form.get("accion") or "").strip()
            id_cat = (request.form.get("id_categoria") or "").strip()

            if accion == "crear":
                nombre_cat = (request.form.get("nombre_categoria") or "").strip()
                desc_cat = (request.form.get("descripcion_categoria") or "").strip()
                if not id_cat or not nombre_cat:
                    flash("ID y nombre de categoría son obligatorios.", "error")
                else:
                    cursor.execute(
                        """
                        INSERT INTO categoria (id_categoria, nombre_categoria, descripcion_categoria)
                        VALUES (%s, %s, %s)
                        """,
                        (id_cat, nombre_cat, desc_cat or None),
                    )
                    conn.commit()
                    flash(f"Categoría '{nombre_cat}' guardada.", "success")

            elif accion == "eliminar":
                cursor.execute("DELETE FROM categoria WHERE id_categoria = %s", (id_cat,))
                conn.commit()
                flash(f"Categoría {id_cat} eliminada.", "success")

            return redirect(url_for("admin_categorias"))

        cursor.execute(
            """
            SELECT id_categoria, nombre_categoria, descripcion_categoria
            FROM categoria
            ORDER BY id_categoria ASC
            """
        )
        categorias = cursor.fetchall()
        return render_template("admin/categorias.html", categorias=categorias)

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error en categorías: {e}", "error")
        return redirect(url_for("admin_categorias"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/admin/tyc", methods=["GET", "POST"])
def admin_tyc():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        if request.method == "POST":
            accion = (request.form.get("accion") or "").strip()
            id_tyc = (request.form.get("id_TyC") or "").strip()

            if accion == "crear":
                id_producto = (request.form.get("id_producto") or "").strip()
                talla = (request.form.get("talla") or "").strip()
                color = (request.form.get("color") or "").strip()
                stock = int(request.form.get("stock") or 0)
                total = float(request.form.get("total") or 0)

                if not id_tyc or not id_producto or not talla or not color:
                    flash("ID TyC, ID producto, talla y color son obligatorios.", "error")
                else:
                    cursor.execute(
                        """
                        INSERT INTO tyc (id_TyC, id_producto, color, stock, talla, total)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (id_tyc, id_producto, color, stock, talla, total),
                    )
                    conn.commit()
                    flash(f"Registro TyC '{id_tyc}' guardado.", "success")

            elif accion == "eliminar":
                cursor.execute("DELETE FROM tyc WHERE id_TyC = %s", (id_tyc,))
                conn.commit()
                flash(f"Registro TyC {id_tyc} eliminado.", "success")

            return redirect(url_for("admin_tyc"))

        cursor.execute(
            """
            SELECT id_TyC, id_producto, color, stock, talla, total
            FROM tyc
            ORDER BY id_TyC ASC
            """
        )
        registros_tyc = cursor.fetchall()
        return render_template("admin/tyc.html", registros_tyc=registros_tyc)

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error en TyC: {e}", "error")
        return redirect(url_for("admin_tyc"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/admin/pagos", methods=["GET", "POST"])
def admin_pagos():
    if not _es_admin():
        flash("Acceso restringido a administradores.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = obtener_conexion()
        cursor = conn.cursor(dictionary=True)

        if request.method == "POST":
            idpagos = (request.form.get("idpagos") or "").strip()
            estado_pago = (request.form.get("estado_pago") or "Pagado").strip()
            cursor.execute(
                "UPDATE pagos SET estado_pago = %s WHERE idpagos = %s",
                (estado_pago, idpagos),
            )
            conn.commit()
            flash(f"Estado del pago {idpagos} actualizado a '{estado_pago}'.", "success")
            return redirect(url_for("admin_pagos"))

        cursor.execute(
            """
            SELECT
                p.idpagos,
                p.metodo_pago,
                p.estado_pago,
                p.fecha_de_pago,
                p.cliente_idcliente,
                c.nombre_apellido
            FROM pagos p
            LEFT JOIN cliente c ON p.cliente_idcliente = c.id_cliente
            ORDER BY p.fecha_de_pago DESC, p.idpagos DESC
            """
        )
        pagos = cursor.fetchall()
        return render_template("admin/pagos.html", pagos=pagos)

    except Error as e:
        if conn:
            conn.rollback()
        flash(f"Error al cargar pagos: {e}", "error")
        return redirect(url_for("admin_pagos"))
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
@app.route("/compra/confirmacion")
def confirmacion_compra():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if not _es_solo_cliente():
        return redirect(url_for("admin_panel"))

    pedido = session.get("ultimo_pedido")
    if not pedido:
        flash("No hay un comprobante de compra reciente para mostrar.", "error")
        return redirect(url_for("cliente_inicio"))

    return render_template("cliente/confirmacion_compra.html", pedido=pedido)

import os
import re


def _obtener_imagenes_catalogo(id_producto: str) -> list[str]:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    carpeta_img = os.path.join(base_dir, "view", "static", "img")
    id_limpio = (id_producto or "").strip()
    id_lower = id_limpio.lower()

    if not id_lower or not os.path.isdir(carpeta_img):
        return [f"{id_limpio.upper()}.jpg"]

    archivos = sorted(os.listdir(carpeta_img))
    mapa_lower = {f.lower(): f for f in archivos}

    encontradas = []

    # 1. Foto principal: PRD_XX.jpg
    principal = f"{id_lower}.jpg"
    if principal in mapa_lower:
        encontradas.append(mapa_lower[principal])

    # 2. Cualquier foto extra del producto: PRD_XX_2.jpg, PRD_XX_3.jpg, PRD_XX_2_blanco.jpg, etc.
    patron_extra = re.compile(rf"^{re.escape(id_lower)}_[^/]+\.jpg$", re.IGNORECASE)
    for nombre_real in archivos:
        if patron_extra.match(nombre_real) and nombre_real not in encontradas:
            encontradas.append(nombre_real)

    if not encontradas:
        encontradas.append(f"{id_limpio.upper()}.jpg")

    return encontradas

if __name__ == "__main__":
    app.run(debug=True)