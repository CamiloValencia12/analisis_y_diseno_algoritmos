DROP TABLE IF EXISTS movimientos;
DROP TABLE IF EXISTS cuentas;
DROP TABLE IF EXISTS clientes;

CREATE TABLE clientes (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    documento TEXT NOT NULL UNIQUE,
    nombre    TEXT NOT NULL,
    apellidos TEXT NOT NULL
);

CREATE TABLE cuentas (
    numero     TEXT PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES clientes(id) ON DELETE CASCADE,
    tipo       TEXT NOT NULL CHECK (tipo IN ('AHORROS', 'CORRIENTE')),
    saldo      INTEGER NOT NULL DEFAULT 0 CHECK (saldo >= 0)
);

CREATE TABLE movimientos (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    numero TEXT NOT NULL REFERENCES cuentas(numero) ON DELETE CASCADE,
    tipo   TEXT NOT NULL CHECK (tipo IN ('DEPOSITO', 'RETIRO')),
    valor  INTEGER NOT NULL CHECK (valor > 0),
    fecha  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
