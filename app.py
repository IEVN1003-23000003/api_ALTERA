from flask import Flask, render_template, request, redirect, url_for, make_response, jsonify
from flask_mysqldb import MySQL
from flask_cors import CORS
from datetime import datetime
from config import config

app = Flask(__name__)
CORS(app, supports_credentials=True)
app.secret_key = "clave_secreta_para_cookies"

app.config.from_object(config['development'])
print("CONFIG EN USO:")
print("HOST:", app.config["MYSQL_HOST"])
print("USER:", app.config["MYSQL_USER"])
print("DB:", app.config["MYSQL_DB"])
conexion = MySQL(app)

# ----------------------------- HOME -----------------------------
@app.route('/')
def home():
    usuario = request.cookies.get('usuario')
    return render_template('home.html', usuario=usuario)

# ----------------------------- LOGIN -----------------------------
@app.route('/auth/loogin', methods=['POST', 'OPTIONS'])
def login():
    try:
        username = request.json.get('username')
        password = request.json.get('password')

        cursor = conexion.connection.cursor()
        sql = """
            SELECT username, password, rol, correo, modeladoAR, foto
            FROM usuarios
            WHERE username = %s
        """
        cursor.execute(sql, (username,))
        datos = cursor.fetchone()

        if datos is None:
            return jsonify({'mensaje': "Usuario no encontrado", 'exito': False})

        db_username, db_password, db_rol, db_correo, db_modeloAR, db_foto = datos

        if password != db_password:
            return jsonify({'mensaje': "Contraseña incorrecta", 'exito': False})

        return jsonify({
            'mensaje': "Login exitoso",
            'exito': True,
            'usuario': db_username,
            'rol': db_rol
        })

    except Exception as ex:
        return jsonify({'mensaje': f"Error en login: {ex}", 'exito': False})


# ----------------------------- LEER USUARIO POR ID -----------------------------
def leer_usuario_bd(id):
    try:
        cursor = conexion.connection.cursor()
        sql = """
            SELECT id, nombre, direccion, rol, correo, telefono,
                   username, password, foto, modeladoAR
            FROM usuarios WHERE id = %s
        """
        cursor.execute(sql, (id,))
        datos = cursor.fetchone()

        if datos:
            keys = ['id','nombre','direccion','rol','correo','telefono',
                    'username','password','foto','modeladoAR']
            return dict(zip(keys, datos))
        return None

    except Exception as ex:
        raise ex


# ----------------------------- LOGOUT -----------------------------
@app.route('/logout')
def logout():
    resp = make_response(redirect(url_for('login')))
    resp.delete_cookie('usuario')
    resp.delete_cookie('rol')
    return resp


# ----------------------------- REGISTRO -----------------------------
@app.route('/modulos/register', methods=['POST', 'OPTIONS'])
def register():
    try:
        data = request.json

        # Validación de username existente
        cursor = conexion.connection.cursor()
        cursor.execute("SELECT id FROM usuarios WHERE username = %s", (data.get('username'),))
        existente = cursor.fetchone()

        if existente:
            return jsonify({"error": "El nombre de usuario ya existe"}), 409

        # SQL con TODAS las columnas de tu tabla
        sql = """
            INSERT INTO usuarios 
            (nombre, direccion, rol, correo, telefono, username, password, foto, modeladoAR)
            VALUES (%s,%s,'cliente',%s,%s,%s,%s,%s,%s)
        """

        valores = (
            data.get('nombre'),
            data.get('direccion', ''),
            data.get('correo'),
            data.get('telefono', ''),
            data.get('username'),
            data.get('password'),
            data.get('foto', ''),
            data.get('modeladoAR', 'DEFAULT')
        )

        cursor.execute(sql, valores)
        conexion.connection.commit()

        return jsonify({'mensaje': "Usuario registrado correctamente", "exito": True})

    except Exception as ex:
        return jsonify({'mensaje': f"Error en registro: {ex}", 'exito': False})
    

## PRODUCTOS
@app.route('/productos', methods=['GET'])
def obtener_productos():
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("""
             SELECT 
        p.id, 
        p.nombre, 
        p.tipo, 
        p.coleccion, 
        CAST(p.precio AS DECIMAL(10,2)) AS precio,
        p.imagen,
        p.modelo3D,
        p.descripcion,
        promo.descuento,
        promo.fecha_inicio,
        promo.fecha_fin,
        promo.activo
    FROM productos p
    LEFT JOIN promociones promo
        ON promo.producto = p.tipo
        AND promo.activo = 1
        
        """)
        filas = cursor.fetchall()

        productos = []
        for row in filas:
            precio_base = row[4]
            descuento = row[8]

            if descuento:
                precio_desc = float(round(precio_base - (precio_base * descuento / 100), 2))
            else:
                precio_desc = float(precio_base)

            productos.append({
                "id": row[0],
                "nombre": row[1],
                "tipo": row[2],
                "coleccion": row[3],
                "precio_original": float(precio_base),
                "precio_con_descuento": precio_desc,
                "descuento": descuento if descuento else 0,
                "tiene_promocion": True if descuento else False,
                "imagen": row[5],
                "modelo3D": row[6],
                "descripcion": row[7]
            })

        return jsonify(productos)

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500
#  GET: UN SOLO PRODUCTO
# ================================
@app.route('/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("""
            SELECT id, nombre, tipo, coleccion, precio, imagen, modelo3D, descripcion 
            FROM productos WHERE id = %s
        """, (id,))
        row = cursor.fetchone()

        if row is None:
            return jsonify({"error": "Producto no encontrado"}), 404

        return jsonify({
            "id": row[0],
            "nombre": row[1],
            "tipo": row[2],
            "coleccion": row[3],
            "precio": row[4],
            "imagen": row[5],
            "modelo3D": row[6],
            "descripcion": row[7]
        })

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


# ================================
#  POST: AGREGAR PRODUCTO
# ================================
@app.route('/productos', methods=['POST'])
def agregar_producto():
    try:
        data = request.json

        sql = """
        INSERT INTO productos (nombre, tipo, coleccion, precio, imagen, modelo3D, descripcion)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        valores = (
            data.get("nombre"),
            data.get("tipo"),
            data.get("coleccion"),
            data.get("precio"),
            data.get("imagen"),
            data.get("modelo3D"),
            data.get("descripcion")
        )

        cursor = conexion.connection.cursor()
        cursor.execute(sql, valores)
        conexion.connection.commit()

        return jsonify({"mensaje": "Producto agregado correctamente"}), 201

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


# ================================
#  PUT: MODIFICAR PRODUCTO
# ================================
@app.route('/productos/<int:id>', methods=['PUT'])
def modificar_producto(id):
    try:
        data = request.json

        sql = """
        UPDATE productos SET 
            nombre=%s, tipo=%s, coleccion=%s, precio=%s, 
            imagen=%s, modelo3D=%s, descripcion=%s
        WHERE id=%s
        """

        valores = (
            data["nombre"],
            data["tipo"],
            data["coleccion"],
            data["precio"],
            data["imagen"],
            data.get("modelo3D"),
            data["descripcion"],
            id
        )

        cursor = conexion.connection.cursor()
        cursor.execute(sql, valores)
        conexion.connection.commit()

        return jsonify({"mensaje": "Producto actualizado"})

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


# ================================
#  DELETE: ELIMINAR PRODUCTO
# ================================
@app.route('/productos/<int:id>', methods=['DELETE'])
def eliminar_producto(id):
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("DELETE FROM productos WHERE id = %s", (id,))
        conexion.connection.commit()
        return jsonify({"mensaje": "Producto eliminado"})

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500







@app.put("/cliente/actualizar")
def actualizar_cliente():
    data = request.json

    usuario = data.get("usuario")
    nombre = data.get("nombre")
    direccion = data.get("direccion")

    conn = conexion.connection
    cursor = conn.cursor()


    cursor.execute("""
        UPDATE usuarios
        SET nombre=%s, direccion=%s
        WHERE username=%s
    """, (nombre, direccion, usuario))

    conn.commit()
    cursor.close()

    return {"exito": True, "mensaje": "Cliente actualizado correctamente"}


# ----------------------------- GASTOS -----------------------------
@app.route('/gastos', methods=['GET'])
def obtener_gastos():
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("SELECT id, fecha, categoria, monto, descripcion FROM gastos")
        datos = cursor.fetchall()
        gastos = []
        for row in datos:
            gastos.append({
                "id": row[0],
                "fecha": row[1].strftime("%Y-%m-%d"),
                "categoria": row[2],
                "monto": float(row[3]),
                "descripcion": row[4]
            })
        return jsonify(gastos)
    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


@app.route('/gastos', methods=['POST'])
def agregar_gasto():
    try:
        data = request.json
        cursor = conexion.connection.cursor()
        sql = "INSERT INTO gastos (fecha, categoria, monto, descripcion) VALUES (%s,%s,%s,%s)"
        cursor.execute(sql, (data['fecha'], data['categoria'], data['monto'], data.get('descripcion','')))
        conexion.connection.commit()
        return jsonify({"mensaje": "Gasto agregado correctamente"}), 201
    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


@app.route('/gastos/<int:id>', methods=['PUT'])
def editar_gasto(id):
    try:
        data = request.json
        cursor = conexion.connection.cursor()
        sql = "UPDATE gastos SET fecha=%s, categoria=%s, monto=%s, descripcion=%s WHERE id=%s"
        cursor.execute(sql, (data['fecha'], data['categoria'], data['monto'], data.get('descripcion',''), id))
        conexion.connection.commit()
        return jsonify({"mensaje": "Gasto actualizado correctamente"})
    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


@app.route('/gastos/<int:id>', methods=['DELETE'])
def eliminar_gasto(id):
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("DELETE FROM gastos WHERE id=%s", (id,))
        conexion.connection.commit()
        return jsonify({"mensaje": "Gasto eliminado correctamente"})
    except Exception as ex:
        return jsonify({"error": str(ex)}), 500








# -------------------------- KPIs --------------------------
@app.route('/kpis')
def kpis():
    total_productos = 0
    cursor = conexion.connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM productos")
    total_productos = cursor.fetchone()[0]

    cursor.execute("SELECT total_ventas, total_clientes FROM kpis")
    ventas_clientes = cursor.fetchone()

    data = {
        "totalProductos": total_productos,
        "ventasRealizadas": ventas_clientes[0],
        "totalClientes": ventas_clientes[1]
    }

    return jsonify(data)

# ---------------------- Productos Populares ----------------------
@app.route('/productos-populares')
def productos_populares():
    cursor = conexion.connection.cursor()
    cursor.execute("SELECT nombre, ventas FROM productos ORDER BY ventas DESC LIMIT 5")
    data = cursor.fetchall()
    productos = [{"nombre": row[0], "ventas": row[1]} for row in data]
    return jsonify(productos)



# ---------------------- Ventas Semanales ----------------------
@app.route('/ventas-semana')
def ventas_semana():
    cursor = conexion.connection.cursor()
    cursor.execute("SELECT dia, total FROM ventas_semanales")
    data = cursor.fetchall()
    ventas = [{"dia": row[0], "total": row[1]} for row in data]
    return jsonify(ventas)


@app.route('/ventas-mes')
def ventas_mes():
    cursor = conexion.connection.cursor()
    cursor.execute("SELECT mes, total FROM ventas_mensuales")
    data = cursor.fetchall()
    ventas = [{"mes": row[0], "total": row[1]} for row in data]
    return jsonify(ventas)





    
@app.route('/soporte', methods=['GET'])
def obtener_mensajes():
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("""
            SELECT id, nombre, correo, mensaje, fecha
            FROM soporte_mensajes
            ORDER BY fecha DESC
        """)
        rows = cursor.fetchall()

        mensajes = []
        for row in rows:
            mensajes.append({
                "id": row[0],
                "nombre": row[1],
                "correo": row[2],
                "mensaje": row[3],
                "fecha": row[4],
            })

        return jsonify(mensajes)

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500
    

@app.route('/soporte', methods=['POST'])
def agregar_mensaje():
    try:
        data = request.json

        sql = """
        INSERT INTO soporte_mensajes (nombre, correo, mensaje)
        VALUES (%s, %s, %s)
        """

        cursor = conexion.connection.cursor()
        cursor.execute(sql, (
            data.get("nombre"),
            data.get("correo"),
            data.get("mensaje")
        ))

        conexion.connection.commit()

        return jsonify({"mensaje": "Mensaje enviado correctamente"}), 201

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


@app.route('/soporte/<int:id>', methods=['DELETE'])
def eliminar_mensaje(id):
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("DELETE FROM soporte_mensajes WHERE id = %s", (id,))
        conexion.connection.commit()

        return jsonify({"mensaje": "Mensaje eliminado"})

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500
    






@app.route('/inventario')
def inventario():
    cursor = conexion.connection.cursor()
    cursor.execute("""
        SELECT id, nombre, stock, stock_minimo, precio, actualizado_en
        FROM productos
    """)

    rows = cursor.fetchall()

    inventario = []
    for row in rows:
        inventario.append({
            "id": row[0],
            "nombre": row[1],
            "stock": row[2],
            "stock_minimo": row[3],
            "precio": row[4],
            "actualizado_en": row[5]
        })

    return jsonify(inventario)

@app.route('/inventario/<int:id>', methods=['PUT'])
def actualizar_inventario(id):
    data = request.get_json()
    nuevo_stock = data['stock']

    cursor = conexion.connection.cursor()

    # Actualizar tabla productos
    cursor.execute("""
        UPDATE productos SET stock=%s WHERE id=%s
    """, (nuevo_stock, id))

    # Registrar en historial
    cursor.execute("""
        INSERT INTO historial_inventario (producto_id, cambio, motivo)
        VALUES (%s, %s, %s)
    """, (id, nuevo_stock, "Actualización manual"))

    conexion.connection.commit()

    return jsonify({"mensaje": "Inventario actualizado"})

##########################################################
@app.route('/finalizar-compra', methods=['POST'])
def finalizar_compra():
    data = request.get_json()
    print("Datos recibidos:", data)
    print("DEBUG DATOS:", data, type(data))

    cliente_username = data['cliente_id']  # <--- AQUÍ VIENE EL USERNAME
    carrito = data['carrito']
    total = data['total']
    direccion = data['direccion']

    cursor = conexion.connection.cursor()

    # INSERTAR ORDEN
    cursor.execute("""
        INSERT INTO ordenes (cliente_username, total, direccion_envio, estado_envio, fecha)
        VALUES (%s, %s, %s, %s, NOW())
    """, (cliente_username, total, direccion, "Pendiente"))

    conexion.connection.commit()

    orden_id = cursor.lastrowid  # ID de la orden recién creada

    # INSERTAR DETALLES DE LA ORDEN
    for item in carrito:
        cursor.execute("""
            INSERT INTO orden_detalle (orden_id, producto_id, cantidad, precio_unitario)
            VALUES (%s, %s, %s, %s)
        """, (
            orden_id,
            item["id"],
            item["cantidad"],
            item["precio"]
        ))
    
    conexion.connection.commit()

    return jsonify({"mensaje": "Compra finalizada con éxito", "orden_id": orden_id})


@app.route('/inventario/alertas')
def alertas_stock():
    cursor = conexion.connection.cursor()
    cursor.execute("""
        SELECT id, nombre, stock, stock_minimo
        FROM productos
        WHERE stock <= stock_minimo
    """)
    data = cursor.fetchall()
    return jsonify(data)

@app.route('/inventario/reporte')
def reporte_inventario():
    cursor = conexion.connection.cursor()
    cursor.execute("""
        SELECT nombre, stock, precio, actualizado_en
        FROM productos
    """)
    data = cursor.fetchall()

    return jsonify(data)





@app.route('/envios/admin')
def ver_envios_admin():
    cursor = conexion.connection.cursor()
    cursor.execute("""
        SELECT o.id AS orden_id,
               u.nombre AS cliente,
               o.total,
               o.fecha,
               o.estado_envio
        FROM ordenes o
        JOIN usuarios u ON o.cliente_username = u.username
        ORDER BY o.fecha DESC
    """)

    rows = cursor.fetchall()

    envios = []
    for r in rows:
        envios.append({
            "orden_id": r[0],
            "cliente": r[1],
            "total": r[2],
            "fecha": r[3],
            "estado_envio": r[4],
        })

    return jsonify(envios)



@app.route('/envios/admin/<int:id>', methods=['PUT'])
def actualizar_estado_envio(id):
    data = request.get_json()
    nuevo_estado = data['estado']

    cursor = conexion.connection.cursor()
    cursor.execute("""
        UPDATE ordenes SET estado_envio=%s WHERE id=%s
    """, (nuevo_estado, id))

    cursor.execute("""
        INSERT INTO historial_pedidos (pedido_id, estado)
        VALUES (%s, %s)
    """, (id, nuevo_estado))

    conexion.connection.commit()

    return jsonify({"mensaje": "Estado actualizado"})



@app.route('/envios/cliente/<string:cliente_username>')
def ver_envio_cliente(cliente_username):
    cursor = conexion.connection.cursor()

    cursor.execute("""
        SELECT o.id AS orden_id,
               o.total,
               o.fecha,
               o.estado_envio,
               d.producto_id,
               p.nombre AS producto,
               d.cantidad,
               d.precio_unitario
        FROM ordenes o
        JOIN orden_detalle d ON o.id = d.orden_id
        JOIN productos p ON p.id = d.producto_id
        WHERE o.cliente_username = %s
        ORDER BY o.fecha DESC
    """, (cliente_username,))

    rows = cursor.fetchall()

    envios = []
    for r in rows:
        envios.append({
            "orden_id": r[0],
            "total": r[1],
            "fecha": r[2],
            "estado_envio": r[3],
            "producto_id": r[4],
            "producto": r[5],
            "cantidad": r[6],
            "precio_unitario": r[7],
        })

    return jsonify(envios)









@app.route('/envios/admin/<int:id>/direccion', methods=['PUT'])
def actualizar_pedido(id):
    data = request.get_json() or {}
    direccion = data.get('direccion_envio')
    if not direccion:
        return jsonify({"error": "No se proporcionó dirección"}), 400

    cursor = conexion.connection.cursor()
    cursor.execute("""
        UPDATE ordenes SET direccion_envio=%s WHERE id=%s
    """, (direccion, id))

    conexion.connection.commit()
    cursor.close()
    return jsonify({"mensaje": "Dirección modificada correctamente"})

@app.route('/envios/admin/stats')
def stats_envios():
    cursor = conexion.connection.cursor()

    # Total de envíos
    cursor.execute("SELECT COUNT(*) FROM ordenes")
    totales = cursor.fetchone()[0]

    # En proceso (pendiente o en camino)
    cursor.execute("SELECT COUNT(*) FROM ordenes WHERE estado_envio IN ('pendiente', 'en camino')")
    en_proceso = cursor.fetchone()[0]

    # Entregados
    cursor.execute("SELECT COUNT(*) FROM ordenes WHERE estado_envio='entregado'")
    entregados = cursor.fetchone()[0]

    return jsonify({
        "totales": totales,
        "enProceso": en_proceso,
        "entregados": entregados
    })

# -----------------------------------
# STATS DE PROVEEDORES
# -----------------------------------
@app.route('/provedores/stats', methods=['GET'])
def proveedores_stats():
    try:
        cursor = conexion.connection.cursor()

        # Total de proveedores
        cursor.execute("SELECT COUNT(*) FROM provedores")
        total = cursor.fetchone()[0]

        # Activos
        cursor.execute("SELECT COUNT(*) FROM provedores WHERE estado = 1")
        activos = cursor.fetchone()[0]

        # Relacionados con productos (cuenta solo los que tienen algo en 'productos')
        try:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM provedores 
                WHERE productos IS NOT NULL AND productos <> ''
            """)
            relacionados = cursor.fetchone()[0]
        except:
            relacionados = 0

        cursor.close()

        return jsonify({
            "total": total,
            "activos": activos,
            "relacionados": relacionados
        }), 200

    except Exception as e:
        print("ERROR /provedores/stats:", e)
        return jsonify({"error": str(e)}), 500



# -----------------------------------
# GET: LISTA DE PROVEEDORES
# -----------------------------------
@app.route('/provedores', methods=['GET'])
def get_provedores():
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("SELECT * FROM provedores")

        columnas = [col[0] for col in cursor.description]
        datos = [dict(zip(columnas, fila)) for fila in cursor.fetchall()]

        cursor.close()
        return jsonify(datos), 200

    except Exception as e:
        print("ERROR GET /provedores:", e)
        return jsonify({"error": str(e)}), 500


# -----------------------------------
# POST: AGREGAR PROVEEDOR
# -----------------------------------
@app.route('/provedores', methods=['POST'])
def add_proveedor():
    try:
        data = request.get_json()

        cursor = conexion.connection.cursor()
        cursor.execute("""
            INSERT INTO provedores (nombre, correo, telefono, estado, productos)
    VALUES (%s, %s, %s, %s, %s)
        """, (
            data['nombre'],
            data['correo'],
            data['telefono'],
            data['estado'],
            data['productos']
        ))

        conexion.connection.commit()
        cursor.close()

        return jsonify({"mensaje": "Proveedor agregado correctamente"})

    except Exception as e:
        print("ERROR POST /provedores:", e)
        return jsonify({"error": str(e)}), 500


# -----------------------------------
# PUT: EDITAR PROVEEDOR
# -----------------------------------
@app.route('/provedores/<int:id>', methods=['PUT'])
def update_proveedor(id):
    try:
        data = request.get_json()

        cursor = conexion.connection.cursor()
        cursor.execute("""
            UPDATE provedores
            SET nombre=%s, correo=%s, telefono=%s, estado=%s, productos=%s
            WHERE id=%s
        """, (
            data['nombre'],
            data['correo'],
            data['telefono'],
            data['estado'],
            data['productos'],
            id
        ))

        conexion.connection.commit()
        cursor.close()

        return jsonify({"mensaje": "Proveedor modificado correctamente"})

    except Exception as e:
        print(f"ERROR PUT /provedores/{id}:", e)
        return jsonify({"error": str(e)}), 500


# -----------------------------------
# GET: OBTENER UN PROVEEDOR POR ID
# -----------------------------------
@app.route('/provedores/<int:id>', methods=['GET'])
def get_proveedor(id):
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("SELECT * FROM provedores WHERE id = %s", (id,))
        fila = cursor.fetchone()

        if fila is None:
            return jsonify({"error": "Proveedor no encontrado"}), 404

        columnas = [col[0] for col in cursor.description]
        proveedor = dict(zip(columnas, fila))

        cursor.close()
        return jsonify(proveedor), 200

    except Exception as e:
        print(f"ERROR GET /provedores/{id}:", e)
        return jsonify({"error": str(e)}), 500


# -----------------------------------
# DELETE: ELIMINAR PROVEEDOR
# -----------------------------------
@app.route('/provedores/<int:id>', methods=['DELETE'])
def delete_proveedor(id):
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("DELETE FROM provedores WHERE id=%s", (id,))
        conexion.connection.commit()
        cursor.close()

        return jsonify({"mensaje": "Proveedor eliminado correctamente"})

    except Exception as e:
        print(f"ERROR DELETE /provedores/{id}:", e)
        return jsonify({"error": str(e)}), 500
    



promociones = []
id_counter = 1

@app.route('/promociones', methods=['GET'])
def get_promociones():
    try:
        cursor = conexion.connection.cursor()
        cursor.execute("""
            SELECT id, nombre, producto, descuento, fecha_inicio, fecha_fin, activo
            FROM promociones
        """)
        rows = cursor.fetchall()

        promos = []
        for row in rows:
            promos.append({
                "id": row[0],
                "nombre": row[1],
                "producto": row[2],
                "descuento": row[3],
                "fechaInicio": str(row[4]),
                "fechaFin": str(row[5]),
                "activo": row[6] == 1
            })

        return jsonify(promos)

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500



@app.route('/promociones/<int:id>', methods=['PUT'])
def actualizar_estado_promocion(id):
    data = request.get_json()
    nuevo_estado = data.get('activo')

    cur = conexion.connection.cursor()
    cur.execute("""
        UPDATE promociones 
        SET activo = %s
        WHERE id = %s
    """, (nuevo_estado, id))

    conexion.connection.commit()
    cur.close()

    return jsonify({"message": "Estado actualizado correctamente"})


@app.route('/promociones', methods=['POST'])
def crear_promocion():
    try:
        data = request.json
        
        sql = """
            INSERT INTO promociones (nombre, producto, descuento, fecha_inicio, fecha_fin, activo)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        valores = (
            data["nombre"],
            data["producto"],
            data["descuento"],
            data["fechaInicio"],
            data["fechaFin"],
            1 if data["activo"] else 0
        )

        cursor = conexion.connection.cursor()
        cursor.execute(sql, valores)
        conexion.connection.commit()

        return jsonify({"mensaje": "Promoción agregada correctamente"}), 201

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500

@app.route('/promociones/<int:id>', methods=['PUT'])
def editar_promocion(id):
    try:
        data = request.json

        sql = """
            UPDATE promociones
            SET nombre = %s,
                producto = %s,
                descuento = %s,
                fecha_inicio = %s,
                fecha_fin = %s,
                activo = %s
            WHERE id = %s
        """

        valores = (
            data["nombre"],
            data["producto"],
            data["descuento"],
            data["fechaInicio"],
            data["fechaFin"],
            1 if data["activo"] else 0,
            id
        )

        cursor = conexion.connection.cursor()
        cursor.execute(sql, valores)
        conexion.connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Promoción no encontrada"}), 404

        return jsonify({"mensaje": "Promoción actualizada correctamente"}), 200

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500


@app.route('/promociones/<int:id>', methods=['DELETE'])
def eliminar_promocion(id):
    try:
        sql = "DELETE FROM promociones WHERE id = %s"
        cursor = conexion.connection.cursor()
        cursor.execute(sql, (id,))
        conexion.connection.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Promoción no encontrada"}), 404

        return jsonify({"mensaje": "Promoción eliminada correctamente"}), 200

    except Exception as ex:
        return jsonify({"error": str(ex)}), 500



@app.route('/usuarios/<username>', methods=['GET'])
def obtener_usuario(username):
    cur = conexion.connection.cursor()
    cur.execute("""
        SELECT id, nombre, direccion, rol, correo, telefono, username, foto
        FROM usuarios
        WHERE username = %s
    """, (username,))
    row = cur.fetchone()

    if not row:
        return jsonify({"error": "Usuario no encontrado"}), 404

    usuario = {
        "id": row[0],
        "nombre": row[1],
        "direccion": row[2],
        "rol": row[3],
        "correo": row[4],
        "telefono": row[5],
        "username": row[6],
        "foto": row[7]
    }

    return jsonify(usuario)
@app.route('/usuarios/<int:id>', methods=['PUT'])
def actualizar_usuario(id):
    data = request.json

    nombre = data.get("nombre")
    direccion = data.get("direccion")
    telefono = data.get("telefono")
    foto = data.get("foto")  # URL directa

    cur = conexion.connection.cursor()

    sql = """
        UPDATE usuarios 
        SET nombre=%s, direccion=%s, telefono=%s, foto=%s
        WHERE id=%s
    """
    valores = (nombre, direccion, telefono, foto, id)

    cur.execute(sql, valores)
    conexion.connection.commit()

    return jsonify({"mensaje": "Usuario actualizado correctamente"})


if __name__ == '__main__':
    app.run(debug=True)




