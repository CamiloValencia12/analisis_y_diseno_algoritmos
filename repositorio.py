#Acceso a la base de datos SQLite
import sqlite3


def conectar(ruta):
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def cargar_clientes(conexion):
    filas = conexion.execute("SELECT * FROM clientes ORDER BY id")
    return [dict(fila) for fila in filas]


def cuentas_de(conexion, cliente_id):
    return conexion.execute(
        "SELECT * FROM cuentas WHERE cliente_id = ? ORDER BY numero", (cliente_id,)).fetchall()


def todas_las_cuentas(conexion):
    filas = conexion.execute(
        "SELECT cu.numero, cu.tipo, cu.saldo, cl.documento, cl.nombre, cl.apellidos "
        "FROM cuentas cu JOIN clientes cl ON cl.id = cu.cliente_id")
    return [dict(fila) for fila in filas]


def _siguiente_numero(conexion):
    fila = conexion.execute("SELECT MAX(CAST(numero AS INTEGER)) FROM cuentas").fetchone()
    return str((fila[0] or 1000) + 1)


def crear_cliente(conexion, documento, nombre, apellidos, tipo, saldo):
    #Crea el cliente y su primera cuenta en una sola transaccion
    with conexion:
        cursor = conexion.execute(
            "INSERT INTO clientes (documento, nombre, apellidos) VALUES (?, ?, ?)",
            (documento, nombre, apellidos))
        conexion.execute("INSERT INTO cuentas VALUES (?, ?, ?, ?)",
                         (_siguiente_numero(conexion), cursor.lastrowid, tipo, saldo))
    return {"id": cursor.lastrowid, "documento": documento,
            "nombre": nombre, "apellidos": apellidos}


def crear_cuenta(conexion, cliente_id, tipo, saldo):
    with conexion:
        numero = _siguiente_numero(conexion)
        conexion.execute("INSERT INTO cuentas VALUES (?, ?, ?, ?)",
                         (numero, cliente_id, tipo, saldo))
    return numero


def eliminar_cliente(conexion, cliente_id):
    with conexion:  # las cuentas y movimientos se borran en cascada
        conexion.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))


def mover_dinero(conexion, numero, tipo, valor):
    #tipo es DEPOSITO o RETIRO. Lanza ValueError si no se puede
    if valor <= 0:
        raise ValueError("El valor debe ser mayor que cero.")
    cambio = valor if tipo == "DEPOSITO" else -valor
    with conexion:
        cursor = conexion.execute(
            "UPDATE cuentas SET saldo = saldo + ? WHERE numero = ? AND saldo + ? >= 0",
            (cambio, numero, cambio))
        if cursor.rowcount == 0:
            raise ValueError("Cuenta inexistente o saldo insuficiente.")
        conexion.execute("INSERT INTO movimientos (numero, tipo, valor) VALUES (?, ?, ?)",
                         (numero, tipo, valor))


def historial(conexion, numero):
    return conexion.execute(
        "SELECT * FROM movimientos WHERE numero = ? ORDER BY id", (numero,)).fetchall()
