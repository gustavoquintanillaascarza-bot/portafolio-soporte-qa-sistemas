# 03 — Reporte de Bugs

**Auditoría:** Sistema de Gestión de Inventario (`02-sistema-inventario-sql`)
**Fecha:** 02/12/2026 · **Auditor:** Analista QA Junior
**Alcance:** inspección de `app.py`, `schema_y_consultas.sql`, `templates/index.html` y
reproducción controlada sobre una copia temporal del proyecto.

> El código del sistema auditado **no fue modificado**. Todas las pruebas destructivas
> se ejecutaron sobre una copia en `%TEMP%`.

---

## Resumen de defectos

| ID | Título | Módulo | Severidad | Prioridad | Estado | Caso |
|---|---|---|---|---|---|---|
| BUG-QA-001 | Borrado en cascada destruye el historial de movimientos | Productos / BD | Alta | Alta | Abierto | TC-017 |
| BUG-QA-002 | Inyección de fórmulas en el Excel exportado | Exportación | Alta | Alta | Abierto | TC-019 |
| BUG-QA-003 | Duplicados con acentos evaden la validación y no hay UNIQUE | Productos | Media | Media | Abierto | TC-004 |
| BUG-QA-004 | Sin límites máximos numéricos: `OverflowError` y HTTP 500 | Validaciones | Media | Media | Abierto | TC-020 |

**Distribución:** 2 Alta · 2 Media · 0 Crítica.

---

## BUG-QA-001 — Borrado en cascada destruye el historial de movimientos

| Campo | Valor |
|---|---|
| **ID** | BUG-QA-001 |
| **Severidad** | Alta |
| **Prioridad** | Alta |
| **Módulo** | Productos / Integridad de base de datos |
| **Caso asociado** | TC-017 |
| **Estado** | Abierto |

### Descripción

Al eliminar un producto, la llave foránea `movimientos.producto_id` está definida con
`ON DELETE CASCADE`. El endpoint de borrado ejecuta un `DELETE` simple y la interfaz
solo muestra una confirmación genérica. Como resultado, se eliminan el producto y **todo
su historial de entradas y salidas**, sin advertencia del volumen afectado ni posibilidad
de recuperación.

### Pasos para reproducir

1. Iniciar la aplicación con la base sembrada.
2. Crear el producto `Producto con historial` (categoría Periféricos, precio $10).
3. Registrar una entrada de 7 unidades para ese producto.
4. Verificar en SQLite: `SELECT COUNT(*) FROM movimientos WHERE producto_id = <id>;` → `1`.
5. En la tabla de inventario, pulsar **Eliminar** y confirmar el diálogo.

### Resultado actual

- Redirección 302 y mensaje “Producto … eliminado con su historial”.
- El producto ya no existe.
- Los movimientos asociados pasan de **1 a 0**.
- No hay papelera, marca de inactivo ni registro de auditoría de quién borró.

### Resultado esperado

- Bloquear el borrado si existen movimientos (HTTP 400/409) con un mensaje del tipo
  “No se puede eliminar: el producto tiene N movimientos”.
- O bien aplicar **borrado lógico** (`activo = 0`) conservando el historial y excluyendo
  el producto de los listados y del stock disponible.
- La confirmación debe indicar cuántos movimientos se verán afectados y exigir una
  acción explícita adicional.

### Evidencia técnica

- `schema_y_consultas.sql` (líneas 56–57):
  ```sql
  FOREIGN KEY (producto_id) REFERENCES productos(id)
      ON UPDATE CASCADE ON DELETE CASCADE
  ```
- `app.py` (líneas 334–345): el endpoint solo comprueba existencia y ejecuta
  `DELETE FROM productos WHERE id = ?`, sin consultar movimientos.
- `templates/index.html` (líneas 321–322): confirmación genérica
  “¿Eliminar este producto y todo su historial de movimientos?”.
- Reproducción: `movimientos antes: 1 | después: 0 | producto existe: 0`.

### Impacto

Pérdida irreversible de trazabilidad de inventario. Impide auditorías de entradas y
salidas, conciliaciones y análisis de rotación. Es un riesgo de cumplimiento y de
negocio, no solo un detalle técnico.

### Sugerencia técnica

1. Cambiar la FK a `ON DELETE RESTRICT` y validar en el endpoint:
   `SELECT COUNT(*) FROM movimientos WHERE producto_id = ?`.
2. Añadir columna `activo INTEGER NOT NULL DEFAULT 1` y filtrar por `activo = 1` en
   listados, KPIs y exportación.
3. Implementar endpoint de baja lógica con motivo y usuario; conservar el registro.
4. Si se requiere borrado físico, exigir rol administrador y registrar en una tabla
   `auditoria` (usuario, fecha, producto, movimientos afectados).

---

## BUG-QA-002 — Inyección de fórmulas en el Excel exportado

| Campo | Valor |
|---|---|
| **ID** | BUG-QA-002 |
| **Severidad** | Alta |
| **Prioridad** | Alta |
| **Módulo** | Exportación Excel |
| **Caso asociado** | TC-019 |
| **Estado** | Abierto |

### Descripción

Los nombres de producto y las notas de movimiento se escriben directamente en el libro
con openpyxl. Si el texto comienza con `=`, openpyxl lo interpreta como **fórmula** y la
almacena como tal. Un usuario podría crear un producto llamado `=1+1` o
`=HYPERLINK("http://sitio-malicioso","Ver inventario")` y el archivo exportado ejecutaría
la fórmula al abrirse en Excel.

> Nota: la interfaz HTML **sí está protegida** por el autoescaping de Jinja2, por lo que
> no se reproduce XSS en la tabla ni en los mensajes flash. El vector real está en el
> archivo Excel entregado a negocio.

### Pasos para reproducir

1. Crear un producto con nombre `=1+1` (categoría Periféricos, precio $5, stock 1).
2. Descargar el reporte desde **Descargar Excel** (`GET /exportar-excel`).
3. Abrir el `.xlsx` con openpyxl y localizar la celda del producto.
4. Inspeccionar `cell.value` y `cell.data_type`.

### Resultado actual

- La celda contiene `=1+1` con `data_type = 'f'` (fórmula), no texto.
- Al abrir en Excel, la celda se evalúa y muestra `2`.
- El mismo comportamiento aplica a nombres de producto en la hoja Movimientos y al
  campo `nota`.

### Resultado esperado

- Todo dato proveniente del usuario debe almacenarse como **texto literal**.
- Un nombre `=1+1` debe verse exactamente `=1+1`, sin evaluación.
- El exportador debe neutralizar prefijos `=`, `+`, `-` y `@`.

### Evidencia técnica

- `app.py` línea 396: `ws.cell(row=i, column=1, value=p["nombre"])`.
- `app.py` línea 455: nombre del producto en la hoja Movimientos.
- `app.py` línea 459: `value=m["nota"]` sin saneamiento.
- Reproducción: `[('Inventario', 'A13', 'f')]` para el valor `=1+1`.

### Impacto

Un archivo generado por el sistema puede ejecutar fórmulas maliciosas en el equipo de
quien lo abre (fuga de datos mediante `HYPERLINK`, solicitudes externas o comandos
legados). Rompe la confianza en el reporte oficial y puede derivar en incidente de
seguridad.

### Sugerencia técnica

```python
PELIGROSOS = ("=", "+", "-", "@")

def texto_seguro(valor):
    texto = "" if valor is None else str(valor)
    return "'" + texto if texto.startswith(PELIGROSOS) else texto
```

Aplicar la función a `nombre`, `categoria`, `nota` y cualquier campo de texto antes de
escribirlo. Alternativamente, forzar `cell.data_type = "s"` después de asignar el valor.
Añadir pruebas con `=1+1`, `+SUM(A1:A2)`, `-2+3`, `@SUM` y `=HYPERLINK(...)`.

---

## BUG-QA-003 — Duplicados con acentos evaden la validación y no hay UNIQUE en BD

| Campo | Valor |
|---|---|
| **ID** | BUG-QA-003 |
| **Severidad** | Media |
| **Prioridad** | Media |
| **Módulo** | Productos |
| **Caso asociado** | TC-004 |
| **Estado** | Abierto |

### Descripción

La aplicación evita duplicados con
`WHERE lower(nombre) = lower(?)`. La función `lower()` nativa de SQLite solo convierte
caracteres ASCII: `Ó` permanece en mayúscula. Por eso `Ratón óptico` y `RATÓN ÓPTICO`
se consideran distintos. Además, la tabla `productos` **no tiene restricción `UNIQUE`
sobre `nombre`**, por lo que la regla solo existe en la capa de aplicación y puede
saltarse con inserciones directas o concurrencia.

### Pasos para reproducir

1. Crear el producto `Ratón QA` (Periféricos, $10, stock 1).
2. Crear `RATÓN QA` con los mismos datos.
3. Consultar: `SELECT id, nombre FROM productos WHERE nombre LIKE '%rat%';`.

### Resultado actual

- Ambas altas responden 302 y se insertan.
- La consulta devuelve dos filas: `Ratón QA` y `RATÓN QA`.
- La variante exacta en minúsculas `ratón qa` sí se bloquea (el ASCII coincide).

### Resultado esperado

- Rechazar cualquier variante que represente el mismo producto tras normalizar
  mayúsculas, minúsculas y acentos.
- Garantizar la unicidad también a nivel de base de datos.

### Evidencia técnica

- `app.py` (líneas 265–267):
  ```python
  if db.execute("SELECT 1 FROM productos WHERE lower(nombre) = lower(?)",
                (nombre,)).fetchone() is not None:
      raise ValueError(f"Ya existe un producto llamado «{nombre}».")
  ```
- `schema_y_consultas.sql` (líneas 30–31): `nombre TEXT NOT NULL CHECK (...)` sin
  `UNIQUE`.
- Reproducción: dos filas persistidas para `Ratón QA` / `RATÓN QA`.

### Impacto

Duplicidad de catálogo, stock dividido entre registros, KPIs inflados y confusión en la
operación. Al no existir `UNIQUE`, una importación o script externo puede volver a
introducir duplicados aunque la app los rechace.

### Sugerencia técnica

1. Añadir `nombre_normalizado TEXT NOT NULL UNIQUE` y calcularlo en la aplicación con
   `unicodedata.normalize("NFKD", nombre)` + eliminación de diacríticos + `casefold()`.
2. Mantener la validación amigable en el endpoint y capturar `sqlite3.IntegrityError`
   para devolver “Ya existe un producto con ese nombre”.
3. Migración: detectar duplicados existentes, consolidar movimientos y stock antes de
   crear el índice único.
4. Añadir caso de regresión con `Ratón`, `RATÓN`, `raton` y `Ratón ` (espacio final).

---

## BUG-QA-004 — Sin límites máximos numéricos: `OverflowError` y HTTP 500

| Campo | Valor |
|---|---|
| **ID** | BUG-QA-004 |
| **Severidad** | Media |
| **Prioridad** | Media |
| **Módulo** | Validaciones |
| **Caso asociado** | TC-020 |
| **Estado** | Abierto |

### Descripción

`_entero()` convierte el valor sin imponer un rango máximo y el endpoint solo valida el
mínimo (`stock >= 0`). Un POST manipulado con un entero mayor a 2⁶³ provoca
`OverflowError` al intentar enlazarlo con SQLite. La excepción no está capturada y Flask
devuelve una página **HTTP 500** con traceback en el log. El formulario tampoco declara
`max`, por lo que la asimetría frontend/backend es total.

Adicionalmente, `_decimal()` acepta `inf` en un POST manipulado: `float("inf") > 0` es
verdadero y supera la validación de precio, aunque luego puede contaminar cálculos y la
exportación.

### Pasos para reproducir

1. Enviar un POST a `/productos` con:
   `nombre=Stock Gigante`, `categoria_id=1`, `precio=10`,
   `stock=10000000000000000000000000`, `stock_minimo=0`.
2. Observar la respuesta y el log del servidor.

### Resultado actual

- `HTTP 500`.
- Log: `OverflowError: Python int too large to convert to SQLite INTEGER`
  en `app.py`, línea 269 (`db.execute`).
- El producto no se inserta, pero el usuario recibe un error genérico y la aplicación
  queda en estado inconsistente desde la perspectiva de la UI.

### Resultado esperado

- `HTTP 400` con mensaje claro: “El stock no puede superar 1,000,000 unidades”.
- Sin traceback expuesto ni excepción no controlada.
- Validación equivalente en el atributo `max` del formulario y en el backend.
- Rechazo de `NaN` e `inf` en precios.

### Evidencia técnica

- `app.py` (líneas 163–177): `_entero` y `_decimal` no tienen cotas superiores ni
  `math.isfinite`.
- `app.py` (líneas 251–261): solo se valida `stock < 0` y `minimo < 0`.
- `app.py` (líneas 276–280): solo se capturan `ValueError` e `IntegrityError`;
  `OverflowError` escapa.
- `templates/index.html` (líneas 189–200): inputs con `min` pero sin `max`.
- Reproducción: `stock=10^25 -> HTTP 500 | insertado: False`.

### Impacto

Error 500 reproducible por cualquier usuario con acceso a la URL, ruido en logs,
posible exposición de trazas y datos inconsistentes si se introducen valores infinitos.
No compromete la integridad del stock por sí solo, pero degrada la robustez y la
experiencia.

### Sugerencia técnica

- Definir constantes `STOCK_MAX = 1_000_000`, `PRECIO_MAX = 1_000_000` y validar en
  `_entero` / `_decimal`.
- Rechazar `NaN` e `inf` con `math.isfinite`.
- Capturar `OverflowError` junto a `ValueError` y devolver 400 con mensaje funcional.
- Añadir `max="1000000"` a los inputs y un caso de regresión con `10²⁵`, `inf` y `NaN`.

---

## Criterios de cierre de defectos

Un defecto se cierra cuando:

1. El código corrige la causa raíz, no solo el síntoma.
2. El caso asociado pasa en una nueva ejecución.
3. Se ejecutan las pruebas de regresión del módulo afectado.
4. La evidencia de la corrección queda adjunta al ticket.

**Re-pruebas mínimas:** TC-004, TC-017, TC-019 y TC-020, más una verificación de que
los flujos positivos TC-002, TC-010, TC-011, TC-016 y TC-018 siguen funcionando.
