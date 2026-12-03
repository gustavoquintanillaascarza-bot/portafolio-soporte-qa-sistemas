# Sistema de Gestión de Inventario — Flask + SQLite3

Aplicación web funcional para administrar un inventario: catálogo de productos por
categoría, registro de entradas y salidas con actualización automática de stock,
alertas de reposición y exportación del reporte a Excel.

## Ejecutar en 3 comandos

```powershell
cd C:\Users\gusta\Desktop\portafolio-ti\02-sistema-inventario-sql
pip install -r requirements.txt
python app.py
```

Abre **http://127.0.0.1:5000** en el navegador. La primera ejecución crea
`inventario.db` con 4 categorías, 12 productos y 15 movimientos de prueba.

> Requiere Python 3.10+ y conexión a Internet para cargar Tailwind CSS y Chart.js
> desde sus CDN.

## Modelo relacional

```
categorias 1 ──── N productos 1 ──── N movimientos
```

| Tabla | Llave primaria | Llaves foráneas | Restricciones |
|---|---|---|---|
| `categorias` | `id` | — | `nombre` único y no vacío (2–60 caracteres) |
| `productos` | `id` | `categoria_id → categorias.id` | `precio > 0`, `stock >= 0`, `stock_minimo >= 0` |
| `movimientos` | `id` | `producto_id → productos.id` | `tipo IN ('entrada','salida')`, `cantidad > 0` |

**Reglas de integridad**

- `ON DELETE RESTRICT` en productos impide borrar una categoría con productos.
- `ON DELETE CASCADE` en movimientos elimina el historial al borrar un producto.
- `PRAGMA foreign_keys = ON` se activa en cada conexión.
- Un trigger (`trg_salida_sin_stock`) rechaza en la base de datos cualquier salida
  mayor al stock disponible, como última barrera de seguridad.
- El stock se actualiza dentro de una transacción: insertar movimiento → validar →
  actualizar producto → `commit`.

### Consultas analíticas incluidas

`schema_y_consultas.sql` contiene el DDL completo y 5 consultas comentadas:

1. Stock crítico por debajo del mínimo, con unidades faltantes.
2. Valor monetario total por categoría (`precio × stock`).
3. Historial de movimientos recientes con producto y categoría.
4. Productos sin movimiento (baja rotación).
5. Top de productos con más salidas acumuladas.

## Rutas de la aplicación

| Método | Ruta | Función |
|---|---|---|
| GET | `/` | Panel con KPIs, gráfico, formularios y tablas |
| POST | `/productos` | Crear producto con validaciones |
| POST | `/movimientos` | Registrar entrada/salida y actualizar stock |
| POST | `/productos/<id>/eliminar` | Eliminar producto y su historial |
| GET | `/exportar-excel` | Descargar reporte `.xlsx` con openpyxl |

## Validaciones del backend

- Nombre de producto entre 2 y 100 caracteres y sin duplicados (sin distinguir mayúsculas).
- Precio estrictamente mayor que cero; stock y mínimo no negativos.
- Categoría existente verificada contra la base de datos.
- Tipo de movimiento válido y cantidad entera mayor que cero.
- Salida rechazada si supera el stock actual, mostrando las unidades disponibles.
- Los errores se muestran en pantalla como mensajes flash y no modifican la base.

## Exportación a Excel

`/exportar-excel` genera un libro con dos hojas:

- **Inventario**: precio, stock, mínimo, estado con fórmula (`=IF(D<E,"Reponer","OK")`),
  valor por producto (`=precio*stock`), total con `=SUM(...)` y formato condicional.
- **Movimientos**: bitácora completa y totales con `=SUMIF(...)` para entradas y salidas.

Los totales son fórmulas reales, por lo que se recalculan al editar el archivo.

## Estructura del proyecto

```
02-sistema-inventario-sql/
├── app.py                      # Servidor Flask, CRUD, validaciones y exportación
├── schema_y_consultas.sql      # DDL + 5 consultas analíticas
├── inventario.db               # Se crea automáticamente al iniciar
├── requirements.txt            # Flask y openpyxl
├── templates/
│   └── index.html              # Interfaz Tailwind + Chart.js
└── README.md
```
