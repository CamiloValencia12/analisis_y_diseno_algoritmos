"""Crea (o reinicia) db/banco.db con 60 clientes ficticios."""
import random
import sqlite3
from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RUTA_BD = CARPETA / "banco.db"

NOMBRES = ["Ana", "Carlos", "María", "Juan", "Laura", "Andrés", "Sofía", "Diego",
           "Camila", "Felipe", "Valentina", "Santiago", "Daniela", "Mateo", "Paula"]
APELLIDOS = ["García", "Rodríguez", "Martínez", "López", "Gómez", "Pérez", "Sánchez",
             "Ramírez", "Torres", "Vargas", "Castro", "Ortiz", "Rojas", "Moreno", "Muñoz"]


def crear_bd(ruta=RUTA_BD, cantidad=60):
    azar = random.Random(2026)  # semilla fija: siempre los mismos datos
    conexion = sqlite3.connect(ruta)
    conexion.executescript((CARPETA / "sql" / "esquema.sql").read_text(encoding="utf-8"))
    documentos = azar.sample(range(10_000_000, 99_999_999), cantidad)
    numero = 1000
    with conexion:
        for documento in documentos:
            apellidos = f"{azar.choice(APELLIDOS)} {azar.choice(APELLIDOS)}"
            cursor = conexion.execute(
                "INSERT INTO clientes (documento, nombre, apellidos) VALUES (?, ?, ?)",
                (str(documento), azar.choice(NOMBRES), apellidos))
            for tipo in azar.sample(["AHORROS", "CORRIENTE"], azar.choice([1, 1, 2])):
                numero += 1
                conexion.execute(
                    "INSERT INTO cuentas VALUES (?, ?, ?, ?)",
                    (str(numero), cursor.lastrowid, tipo, azar.randrange(0, 5_000_000, 1000)))
    conexion.close()


if __name__ == "__main__":
    crear_bd()
    print(f"Base de datos creada en {RUTA_BD}")
