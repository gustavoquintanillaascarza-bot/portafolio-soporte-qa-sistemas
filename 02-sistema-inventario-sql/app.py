# -*- coding: utf-8 -*-
"""
Sistema de Gestión de Inventario
Flask + SQLite3 + openpyxl
"""
import os
import sqlite3
from datetime import datetime
from io import BytesIO

from flask import (Flask, flash, g, redirect, render_template, request,
                   send_file, url_for)
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "inventario.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema_y_consultas.sql")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "inventario-sqlite-demo-2026")

NAVY = "1E2761"
LIGHT = "EEF1F8"
WHITE = "FFFFFF"
THIN = Side(style="thin", color="C9CEDC")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


# ---------------------------------------------------------------------
# Base de datos
# ---------------------------------------------------------------------
def get_db():
    """Conexión por request, con filas tipo diccionario y FKs activas."""
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


CATEGORIAS_SEED = [
    ("Periféricos", "Teclados, mouse, hubs y cámaras para puestos de trabajo."),
    ("Monitores", "Pantallas LED y QHD para estaciones de oficina."),
    ("Equipos de cómputo", "Laptops, desktops y componentes internos."),
    ("Cables y adaptadores", "Cableado, docks y adaptadores de conectividad."),
]

# nombre, categoría, precio, stock inicial, stock mínimo
PRODUCTOS_SEED = [
    ("Teclado mecánico RGB", "Periféricos", 45.90, 10, 10),
    ("Mouse inalámbrico Logitech M185", "Periféricos", 18.50, 18, 15),
    ("Hub USB 4 puertos", "Periféricos", 24.00, 22, 8),
    ("Webcam Full HD 1080p", "Periféricos", 39.90, 6, 10),
    ("Monitor LED 24\" Full HD", "Monitores", 159.99, 10, 6),
    ("Monitor 27\" QHD", "Monitores", 289.00, 8, 5),
    ("Laptop 14\" i5 16GB", "Equipos de cómputo", 749.00, 10, 4),
    ("Desktop Mini i7", "Equipos de cómputo", 899.00, 6, 3),
    ("SSD NVMe 1TB", "Equipos de cómputo", 119.00, 2, 10),
    ("Cable HDMI 2 m", "Cables y adaptadores", 7.25, 25, 20),
    ("Cable USB-C 1.5 m", "Cables y adaptadores", 9.90, 35, 15),
    ("Docking station USB-C", "Cables y adaptadores", 89.00, 2, 8),
]

# producto, tipo, cantidad, fecha, nota
MOVIMIENTOS_SEED = [
    ("Teclado mecánico RGB", "entrada", 20, "2026-11-02 09:15:00", "Compra inicial a proveedor"),
    ("Mouse inalámbrico Logitech M185", "entrada", 30, "2026-11-02 09:20:00", "Compra inicial a proveedor"),
    ("Monitor LED 24\" Full HD", "entrada", 10, "2026-11-03 11:00:00", "Reposición de stock"),
    ("Teclado mecánico RGB", "salida", 5, "2026-11-04 15:30:00", "Entrega área de diseño"),
    ("Cable HDMI 2 m", "entrada", 50, "2026-11-05 10:05:00", "Pedido mensual de cableado"),
    ("Mouse inalámbrico Logitech M185", "salida", 8, "2026-11-06 12:40:00", "Reposición de puestos"),
    ("Laptop 14\" i5 16GB", "entrada", 6, "2026-11-09 08:50:00", "Compra para onboarding"),
    ("Monitor LED 24\" Full HD", "salida", 2, "2026-11-10 16:10:00", "Instalación sala de juntas"),
    ("SSD NVMe 1TB", "entrada", 10, "2026-11-11 09:30:00", "Compra para servidores"),
    ("SSD NVMe 1TB", "salida", 3, "2026-11-12 14:00:00", "Actualización de servidor"),
    ("Docking station USB-C", "entrada", 5, "2026-11-13 10:45:00", "Reposición de accesorios"),
    ("Docking station USB-C", "salida", 2, "2026-11-16 11:20:00", "Puesto de dirección"),
    ("Webcam Full HD 1080p", "entrada", 8, "2026-11-17 09:00:00", "Compra para videollamadas"),
    ("Cable HDMI 2 m", "salida", 15, "2026-11-18 13:15:00", "Cableado nuevo piso"),
    ("Laptop 14\" i5 16GB", "salida", 4, "2026-11-20 08:40:00", "Onboarding equipo comercial"),
]


def inicializar_bd():
    """Crea inventario.db con esquema, categorías, productos y movimientos."""
    if os.path.exists(DB_PATH):
        return
    with open(SCHEMA_PATH, encoding="utf-8") as fh:
        esquema = fh.read()

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(esquema)
        conn.execute("PRAGMA foreign_keys = ON")

        ids_cat = {}
        for nombre, descripcion in CATEGORIAS_SEED:
            cur = conn.execute(
                "INSERT INTO categorias (nombre, descripcion) VALUES (?, ?)",
                (nombre, descripcion))
            ids_cat[nombre] = cur.lastrowid

        ids_prod = {}
        for nombre, categoria, precio, stock, minimo in PRODUCTOS_SEED:
            cur = conn.execute(
                """INSERT INTO productos
                   (nombre, categoria_id, precio, stock, stock_minimo)
                   VALUES (?, ?, ?, ?, ?)""",
                (nombre, ids_cat[categoria], precio, stock, minimo))
            ids_prod[nombre] = cur.lastrowid

        for nombre, tipo, cantidad, fecha, nota in MOVIMIENTOS_SEED:
            pid = ids_prod[nombre]
            actual = conn.execute(
                "SELECT stock FROM productos WHERE id = ?", (pid,)).fetchone()[0]
            if tipo == "salida" and cantidad > actual:
                raise ValueError(f"Seed inválido: salida de {nombre} supera el stock")
            conn.execute(
                """INSERT INTO movimientos (producto_id, tipo, cantidad, nota, fecha)
                   VALUES (?, ?, ?, ?, ?)""",
                (pid, tipo, cantidad, nota, fecha))
            delta = cantidad if tipo == "entrada" else -cantidad
            conn.execute(
                "UPDATE productos SET stock = stock + ? WHERE id = ?", (delta, pid))

        conn.commit()
    except Exception:
        conn.close()
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
        raise
    finally:
        try:
            conn.close()
        except sqlite3.ProgrammingError:
            pass


inicializar_bd()


# ---------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------
@app.template_filter("moneda")
def formato_moneda(valor):
    try:
        return f"${float(valor):,.2f}"
    except (TypeError, ValueError):
        return "$0.00"


def _entero(valor, campo):
    """Convierte a entero y lanza ValueError con mensaje legible."""
    try:
        numero = int(str(valor).strip())
    except (TypeError, ValueError):
        raise ValueError(f"El campo «{campo}» debe ser un número entero.")
    return numero


def _decimal(valor, campo):
    try:
        numero = float(str(valor).replace(",", ".").strip())
    except (TypeError, ValueError):
        raise ValueError(f"El campo «{campo}» debe ser un número válido.")
    return numero


@app.context_processor
def inyectar_fecha():
    return {"hoy": datetime.now().strftime("%d/%m/%Y")}


# ---------------------------------------------------------------------
# Vistas
# ---------------------------------------------------------------------
@app.get("/")
def index():
    db = get_db()
    productos = db.execute(
        """SELECT p.*, c.nombre AS categoria,
                  ROUND(p.precio * p.stock, 2) AS valor
           FROM productos p
           JOIN categorias c ON c.id = p.categoria_id
           ORDER BY p.nombre COLLATE NOCASE"""
    ).fetchall()

    categorias = db.execute(
        "SELECT * FROM categorias ORDER BY nombre COLLATE NOCASE").fetchall()

    resumen = db.execute(
        """SELECT COUNT(*) AS total,
                  COALESCE(SUM(precio * stock), 0) AS valor,
                  COALESCE(SUM(CASE WHEN stock < stock_minimo THEN 1 ELSE 0 END), 0) AS alertas
           FROM productos"""
    ).fetchone()

    por_categoria = db.execute(
        """SELECT c.nombre AS categoria,
                  COALESCE(SUM(p.stock), 0) AS unidades,
                  ROUND(COALESCE(SUM(p.precio * p.stock), 0), 2) AS valor
           FROM categorias c
           LEFT JOIN productos p ON p.categoria_id = c.id
           GROUP BY c.id, c.nombre
           ORDER BY c.nombre COLLATE NOCASE"""
    ).fetchall()

    movimientos = db.execute(
        """SELECT m.id, m.fecha, m.tipo, m.cantidad, m.nota,
                  p.nombre AS producto, c.nombre AS categoria
           FROM movimientos m
           JOIN productos p ON p.id = m.producto_id
           JOIN categorias c ON c.id = p.categoria_id
           ORDER BY m.fecha DESC, m.id DESC
           LIMIT 8"""
    ).fetchall()

    return render_template(
        "index.html",
        productos=productos,
        categorias=categorias,
        movimientos=movimientos,
        total_productos=resumen["total"],
        valor_total=resumen["valor"],
        alertas=resumen["alertas"],
        por_categoria=por_categoria,
        chart_labels=[c["categoria"] for c in por_categoria],
        chart_stock=[c["unidades"] for c in por_categoria],
        chart_valor=[c["valor"] for c in por_categoria],
    )


@app.post("/productos")
def crear_producto():
    db = get_db()
    nombre = request.form.get("nombre", "").strip()
    try:
        categoria_id = _entero(request.form.get("categoria_id"), "Categoría")
        precio = _decimal(request.form.get("precio"), "Precio unitario")
        stock = _entero(request.form.get("stock"), "Stock inicial")
        minimo = _entero(request.form.get("stock_minimo"), "Stock mínimo")

        if len(nombre) < 2 or len(nombre) > 100:
            raise ValueError("El nombre debe tener entre 2 y 100 caracteres.")
        if precio <= 0:
            raise ValueError("El precio debe ser mayor que cero.")
        if stock < 0:
            raise ValueError("El stock inicial no puede ser negativo.")
        if minimo < 0:
            raise ValueError("El stock mínimo no puede ser negativo.")
        if db.execute("SELECT 1 FROM categorias WHERE id = ?",
                      (categoria_id,)).fetchone() is None:
            raise ValueError("La categoría seleccionada no existe.")
        if db.execute("SELECT 1 FROM productos WHERE lower(nombre) = lower(?)",
                      (nombre,)).fetchone() is not None:
            raise ValueError(f"Ya existe un producto llamado «{nombre}».")

        db.execute(
            """INSERT INTO productos
               (nombre, categoria_id, precio, stock, stock_minimo)
               VALUES (?, ?, ?, ?, ?)""",
            (nombre, categoria_id, precio, stock, minimo))
        db.commit()
        flash(f"Producto «{nombre}» creado correctamente.", "success")
    except ValueError as err:
        flash(str(err), "error")
    except sqlite3.IntegrityError as err:
        db.rollback()
        flash(f"No se pudo guardar el producto: {err}", "error")

    return redirect(url_for("index"))


@app.post("/movimientos")
def registrar_movimiento():
    db = get_db()
    try:
        producto_id = _entero(request.form.get("producto_id"), "Producto")
        cantidad = _entero(request.form.get("cantidad"), "Cantidad")
        tipo = request.form.get("tipo", "").strip().lower()
        nota = request.form.get("nota", "").strip()[:200]

        if tipo not in ("entrada", "salida"):
            raise ValueError("El tipo de movimiento debe ser entrada o salida.")
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que cero.")

        producto = db.execute(
            "SELECT id, nombre, stock FROM productos WHERE id = ?",
            (producto_id,)).fetchone()
        if producto is None:
            raise ValueError("El producto seleccionado no existe.")

        if tipo == "salida" and cantidad > producto["stock"]:
            raise ValueError(
                f"Stock insuficiente: «{producto['nombre']}» tiene "
                f"{producto['stock']} unidades y se intentaron retirar {cantidad}.")

        # Se inserta primero el movimiento (el trigger valida el stock)
        # y luego se actualiza el stock dentro de la misma transacción.
        db.execute(
            """INSERT INTO movimientos (producto_id, tipo, cantidad, nota)
               VALUES (?, ?, ?, ?)""",
            (producto_id, tipo, cantidad, nota))
        delta = cantidad if tipo == "entrada" else -cantidad
        db.execute("UPDATE productos SET stock = stock + ? WHERE id = ?",
                   (delta, producto_id))
        db.commit()

        accion = "Entrada" if tipo == "entrada" else "Salida"
        flash(f"{accion} de {cantidad} unidades de «{producto['nombre']}» registrada.",
              "success")
    except ValueError as err:
        db.rollback()
        flash(str(err), "error")
    except sqlite3.IntegrityError as err:
        db.rollback()
        flash(f"Operación rechazada por la base de datos: {err}", "error")

    return redirect(url_for("index"))


@app.post("/productos/<int:producto_id>/eliminar")
def eliminar_producto(producto_id):
    db = get_db()
    producto = db.execute(
        "SELECT nombre FROM productos WHERE id = ?", (producto_id,)).fetchone()
    if producto is None:
        flash("El producto ya no existe.", "error")
    else:
        db.execute("DELETE FROM productos WHERE id = ?", (producto_id,))
        db.commit()
        flash(f"Producto «{producto['nombre']}» eliminado con su historial.", "success")
    return redirect(url_for("index"))


# ---------------------------------------------------------------------
# Exportación a Excel (openpyxl)
# ---------------------------------------------------------------------
def _encabezado(ws, fila, etiquetas):
    for col, etiqueta in enumerate(etiquetas, start=1):
        celda = ws.cell(row=fila, column=col, value=etiqueta)
        celda.font = Font(bold=True, color=WHITE, size=11)
        celda.fill = PatternFill("solid", start_color=NAVY)
        celda.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        celda.border = BORDER
    ws.row_dimensions[fila].height = 26


@app.get("/exportar-excel")
def exportar_excel():
    db = get_db()
    productos = db.execute(
        """SELECT p.id, p.nombre, c.nombre AS categoria, p.precio,
                  p.stock, p.stock_minimo
           FROM productos p
           JOIN categorias c ON c.id = p.categoria_id
           ORDER BY c.nombre, p.nombre""").fetchall()
    movimientos = db.execute(
        """SELECT m.id, m.fecha, m.tipo, p.nombre AS producto,
                  c.nombre AS categoria, m.cantidad, m.nota
           FROM movimientos m
           JOIN productos p ON p.id = m.producto_id
           JOIN categorias c ON c.id = p.categoria_id
           ORDER BY m.fecha DESC, m.id DESC""").fetchall()

    wb = Workbook()

    # ---------------- Hoja Inventario ----------------
    ws = wb.active
    ws.title = "Inventario"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:G1")
    ws["A1"] = "Reporte de inventario"
    ws["A1"].font = Font(bold=True, size=15, color=NAVY)
    ws["A2"] = f"Generado el {datetime.now():%d/%m/%Y %H:%M}"
    ws["A2"].font = Font(italic=True, size=9, color="666666")
    ws.merge_cells("A2:G2")

    _encabezado(ws, 4, ["Producto", "Categoría", "Precio unitario",
                        "Stock", "Stock mínimo", "Estado", "Valor inventario"])

    for i, p in enumerate(productos, start=5):
        ws.cell(row=i, column=1, value=p["nombre"]).border = BORDER
        ws.cell(row=i, column=2, value=p["categoria"]).border = BORDER
        precio = ws.cell(row=i, column=3, value=p["precio"])
        precio.number_format = '"$"#,##0.00'
        precio.border = BORDER
        ws.cell(row=i, column=4, value=p["stock"]).border = BORDER
        ws.cell(row=i, column=5, value=p["stock_minimo"]).border = BORDER
        estado = ws.cell(row=i, column=6,
                         value=f'=IF(D{i}<E{i},"Reponer","OK")')
        estado.border = BORDER
        estado.alignment = Alignment(horizontal="center")
        valor = ws.cell(row=i, column=7, value=f"=C{i}*D{i}")
        valor.number_format = '"$"#,##0.00'
        valor.border = BORDER

    ultima = max(4, 4 + len(productos))
    total_fila = ultima + 1
    ws.cell(row=total_fila, column=1, value="VALOR TOTAL DEL INVENTARIO")
    ws.merge_cells(start_row=total_fila, start_column=1,
                   end_row=total_fila, end_column=6)
    ws.cell(row=total_fila, column=1).font = Font(bold=True, color=NAVY)
    ws.cell(row=total_fila, column=1).alignment = Alignment(horizontal="right")
    total = ws.cell(row=total_fila, column=7, value=f"=SUM(G5:G{ultima})")
    total.number_format = '"$"#,##0.00'
    total.font = Font(bold=True, color=NAVY)
    for col in range(1, 8):
        ws.cell(row=total_fila, column=col).fill = PatternFill("solid", start_color=LIGHT)
        ws.cell(row=total_fila, column=col).border = BORDER

    ws.conditional_formatting.add(
        f"D5:D{ultima}",
        FormulaRule(formula=[f"$D5<$E5"],
                    fill=PatternFill("solid", start_color="FFC7CE"),
                    font=Font(color="9C0006", bold=True)))
    ws.conditional_formatting.add(
        f"F5:F{ultima}",
        CellIsRule(operator="equal", formula=['"Reponer"'],
                   fill=PatternFill("solid", start_color="FFC7CE"),
                   font=Font(color="9C0006", bold=True)))

    for col, ancho in zip("ABCDEFG", [38, 24, 16, 10, 14, 12, 18]):
        ws.column_dimensions[col].width = ancho
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:G{ultima}"

    # ---------------- Hoja Movimientos ----------------
    wm = wb.create_sheet("Movimientos")
    wm.sheet_view.showGridLines = False
    wm.merge_cells("A1:G1")
    wm["A1"] = "Historial de movimientos"
    wm["A1"].font = Font(bold=True, size=15, color=NAVY)

    _encabezado(wm, 3, ["ID", "Fecha", "Tipo", "Producto",
                        "Categoría", "Cantidad", "Nota"])
    for i, m in enumerate(movimientos, start=4):
        wm.cell(row=i, column=1, value=m["id"]).alignment = Alignment(horizontal="center")
        wm.cell(row=i, column=2, value=m["fecha"])
        tipo = wm.cell(row=i, column=3, value=m["tipo"].capitalize())
        tipo.alignment = Alignment(horizontal="center")
        wm.cell(row=i, column=4, value=m["producto"])
        wm.cell(row=i, column=5, value=m["categoria"])
        cant = wm.cell(row=i, column=6, value=m["cantidad"])
        cant.alignment = Alignment(horizontal="center")
        wm.cell(row=i, column=7, value=m["nota"])
        for col in range(1, 8):
            wm.cell(row=i, column=col).border = BORDER

    ultima_m = max(3, 3 + len(movimientos))
    resumen_fila = ultima_m + 2
    wm.cell(row=resumen_fila, column=5, value="Unidades de entrada:")
    wm.cell(row=resumen_fila, column=5).font = Font(bold=True)
    wm.cell(row=resumen_fila, column=5).alignment = Alignment(horizontal="right")
    entradas = wm.cell(row=resumen_fila, column=6,
                       value=f'=SUMIF(C4:C{ultima_m},"Entrada",F4:F{ultima_m})')
    entradas.font = Font(bold=True, color="006100")

    wm.cell(row=resumen_fila + 1, column=5, value="Unidades de salida:")
    wm.cell(row=resumen_fila + 1, column=5).font = Font(bold=True)
    wm.cell(row=resumen_fila + 1, column=5).alignment = Alignment(horizontal="right")
    salidas = wm.cell(row=resumen_fila + 1, column=6,
                      value=f'=SUMIF(C4:C{ultima_m},"Salida",F4:F{ultima_m})')
    salidas.font = Font(bold=True, color="9C0006")

    for col, ancho in zip("ABCDEFG", [8, 20, 12, 36, 24, 10, 44]):
        wm.column_dimensions[col].width = ancho
    wm.freeze_panes = "A4"
    wm.auto_filter.ref = f"A3:G{ultima_m}"

    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    nombre = f"inventario_{datetime.now():%Y%m%d_%H%M}.xlsx"
    return send_file(
        buffer,
        as_attachment=True,
        download_name=nombre,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
