-- =====================================================================
-- Sistema de Gestión de Inventario — Esquema relacional (SQLite 3)
-- Ejecutar con: sqlite3 inventario.db < schema_y_consultas.sql
-- =====================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS movimientos;
DROP TABLE IF EXISTS productos;
DROP TABLE IF EXISTS categorias;

-- ---------------------------------------------------------------------
-- 1. Categorías: agrupa los productos por familia.
-- ---------------------------------------------------------------------
CREATE TABLE categorias (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT    NOT NULL UNIQUE
                CHECK (length(trim(nombre)) BETWEEN 2 AND 60),
    descripcion TEXT    DEFAULT '',
    creado_en   TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- ---------------------------------------------------------------------
-- 2. Productos: precio y stock validados desde la base de datos.
--    categoria_id es llave foránea; si se borra la categoría, se impide
--    dejar productos huérfanos (RESTRICT).
-- ---------------------------------------------------------------------
CREATE TABLE productos (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT    NOT NULL
                 CHECK (length(trim(nombre)) BETWEEN 2 AND 100),
    categoria_id INTEGER NOT NULL,
    precio       REAL    NOT NULL CHECK (precio > 0),
    stock        INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    stock_minimo INTEGER NOT NULL DEFAULT 0 CHECK (stock_minimo >= 0),
    creado_en    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE INDEX idx_productos_categoria ON productos(categoria_id);
CREATE INDEX idx_productos_stock     ON productos(stock, stock_minimo);

-- ---------------------------------------------------------------------
-- 3. Movimientos: bitácora de entradas y salidas. El stock del producto
--    se actualiza desde la aplicación dentro de una transacción; el
--    trigger siguiente es la última barrera contra stock negativo.
-- ---------------------------------------------------------------------
CREATE TABLE movimientos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL,
    tipo        TEXT    NOT NULL CHECK (tipo IN ('entrada', 'salida')),
    cantidad    INTEGER NOT NULL CHECK (cantidad > 0),
    nota        TEXT    DEFAULT '',
    fecha       TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
        ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE INDEX idx_movimientos_producto ON movimientos(producto_id);
CREATE INDEX idx_movimientos_fecha    ON movimientos(fecha DESC);

-- Trigger de seguridad: impide una salida mayor al stock disponible,
-- incluso si alguien inserta directo en la base de datos.
CREATE TRIGGER trg_salida_sin_stock
BEFORE INSERT ON movimientos
WHEN NEW.tipo = 'salida'
 AND NEW.cantidad > (SELECT stock FROM productos WHERE id = NEW.producto_id)
BEGIN
    SELECT RAISE(ABORT, 'Stock insuficiente para registrar la salida');
END;

-- =====================================================================
-- CONSULTAS ANALÍTICAS
-- =====================================================================

-- Q1. Stock crítico: productos por debajo de su mínimo operativo.
--     Se usa <= para incluir el punto exacto de reposición.
SELECT p.id,
       p.nombre,
       c.nombre                AS categoria,
       p.stock,
       p.stock_minimo,
       (p.stock_minimo - p.stock) AS unidades_faltantes
FROM productos p
JOIN categorias c ON c.id = p.categoria_id
WHERE p.stock < p.stock_minimo
ORDER BY unidades_faltantes DESC, p.nombre;

-- Q2. Valor monetario total por categoría (precio × stock).
SELECT c.nombre                         AS categoria,
       COUNT(p.id)                      AS productos,
       COALESCE(SUM(p.stock), 0)        AS unidades,
       ROUND(COALESCE(SUM(p.precio * p.stock), 0), 2) AS valor_total
FROM categorias c
LEFT JOIN productos p ON p.categoria_id = c.id
GROUP BY c.id, c.nombre
ORDER BY valor_total DESC;

-- Q3. Historial de movimientos recientes con producto y categoría.
SELECT m.id,
       m.fecha,
       m.tipo,
       m.cantidad,
       p.nombre         AS producto,
       c.nombre         AS categoria,
       m.nota
FROM movimientos m
JOIN productos p  ON p.id = m.producto_id
JOIN categorias c ON c.id = p.categoria_id
ORDER BY m.fecha DESC, m.id DESC
LIMIT 20;

-- Q4. Productos sin movimiento: candidatos a revisión de rotación.
SELECT p.id,
       p.nombre,
       c.nombre AS categoria,
       p.stock,
       p.creado_en
FROM productos p
JOIN categorias c ON c.id = p.categoria_id
WHERE NOT EXISTS (
    SELECT 1 FROM movimientos m WHERE m.producto_id = p.id
)
ORDER BY p.stock DESC;

-- Q5. Top productos con más salidas acumuladas.
SELECT p.nombre                        AS producto,
       c.nombre                        AS categoria,
       SUM(m.cantidad)                 AS unidades_salidas,
       COUNT(m.id)                     AS numero_salidas
FROM movimientos m
JOIN productos p  ON p.id = m.producto_id
JOIN categorias c ON c.id = p.categoria_id
WHERE m.tipo = 'salida'
GROUP BY p.id, p.nombre, c.nombre
ORDER BY unidades_salidas DESC
LIMIT 5;
