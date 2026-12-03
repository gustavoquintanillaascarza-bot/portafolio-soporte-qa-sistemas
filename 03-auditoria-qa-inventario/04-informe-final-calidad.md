# 04 — Informe Final de Calidad

**Proyecto:** Sistema de Gestión de Inventario (`02-sistema-inventario-sql`)
**Auditoría:** Funcional, manual y de inspección de código
**Fecha:** 02/12/2026
**Auditor:** Analista QA Junior
**Documentos base:** `README.md`, `01-plan-de-pruebas.md`, `02-matriz-casos-de-prueba.xlsx`, `03-reporte-de-bugs.md`

---

## 1. Dictamen final

# ❌ NO APTO PARA PRODUCCIÓN

El sistema es funcional para demostración y uso local controlado, pero **no cumple el
criterio de salida** acordado: 80 % de aprobación frente a un mínimo de 95 %, y dos
defectos de severidad Alta abiertos que afectan la trazabilidad del inventario y la
seguridad del reporte exportado.

Se recomienda **no desplegar** hasta corregir BUG-QA-001 y BUG-QA-002, ejecutar las
pruebas de regresión y repetir la auditoría sobre la nueva build.

---

## 2. Métricas de la auditoría

| Indicador | Resultado | Umbral | Estado |
|---|---|---|---|
| Casos planificados / ejecutados | 20 / 20 | 100 % | ✅ |
| Casos aprobados | 16 (80 %) | ≥ 95 % | ❌ |
| Casos fallidos | 4 (20 %) | ≤ 5 % | ❌ |
| Defectos Críticos | 0 | 0 | ✅ |
| Defectos Alta | 2 | 0 | ❌ |
| Defectos Media | 2 | Sin umbral | ⚠️ |
| Módulos con al menos un fallo | 3 de 5 | — | ⚠️ |
| Cobertura de requisitos declarados | 100 % | 100 % | ✅ |
| Casos positivos aprobados | 6 / 6 | 100 % | ✅ |
| Casos negativos aprobados | 5 / 7 | 100 % | ❌ |
| Casos de valor borde aprobados | 5 / 7 | 100 % | ❌ |

**Lectura:** el flujo feliz está bien cubierto y funciona. Las debilidades se concentran
en los bordes: datos manipulados, caracteres no ASCII, valores extremos y operaciones
destructivas.

---

## 3. Resultado por módulo

| Módulo | Aprobados | Fallidos | % | Conclusión |
|---|---|---|---|---|
| Interfaz | 1 | 0 | 100 % | Sin hallazgos funcionales |
| Productos | 8 | 2 | 80 % | Duplicados y borrado destructivo |
| Movimientos | 6 | 0 | 100 % | Validaciones y trigger correctos |
| Exportación Excel | 1 | 1 | 50 % | Riesgo de inyección de fórmulas |
| Validaciones | 0 | 1 | 0 % | Sin cotas máximas; error 500 |

---

## 4. Hallazgos priorizados

| Orden | ID | Hallazgo | Severidad | Impacto de negocio |
|---|---|---|---|---|
| 1 | BUG-QA-001 | Borrado en cascada del historial | Alta | Pérdida irreversible de trazabilidad y auditoría |
| 2 | BUG-QA-002 | Inyección de fórmulas en Excel | Alta | Riesgo de seguridad al abrir el reporte |
| 3 | BUG-QA-003 | Duplicados con acentos sin UNIQUE | Media | Catálogo duplicado, stock y KPIs inconsistentes |
| 4 | BUG-QA-004 | Sin límites numéricos máximos | Media | Error 500 reproducible y logs con traceback |

**Fortalezas que deben preservarse durante la corrección**

- Validación de precio, stock, cantidad y salida mayor al stock con mensajes claros.
- Consultas parametrizadas (sin inyección SQL en los flujos evaluados).
- Trigger de base de datos como segunda barrera contra stock negativo.
- Autoescaping de Jinja2 en la interfaz.
- Exportación con fórmulas reales y formato condicional.

---

## 5. Riesgos identificados (más allá de los 4 bugs)

Estos riesgos no forman parte de los 20 casos, pero condicionan el pase a producción.

### 5.1 Seguridad

| Riesgo | Evidencia | Nivel |
|---|---|---|
| Sin autenticación ni autorización | Cualquier persona con la URL puede crear, mover o borrar inventario | **Alto** |
| Sin protección CSRF | Los POST de alta, movimiento y borrado no llevan token | **Alto** |
| Clave secreta por defecto | `app.py:23` usa `"inventario-sqlite-demo-2026"` si no hay variable de entorno | Medio |
| Modo debug activo | `app.py:497` ejecuta `debug=True`; expone el depurador si se publica | **Alto** |
| Sin cabeceras de seguridad | No hay CSP, HSTS ni `X-Content-Type-Options` | Medio |
| Dependencia de CDN | Tailwind y Chart.js se cargan desde Internet; sin red la UI se degrada | Bajo |

### 5.2 Datos y persistencia

| Riesgo | Evidencia | Nivel |
|---|---|---|
| Dinero almacenado como `REAL` | `schema_y_consultas.sql:33`; errores de redondeo en sumas y reportes | Medio |
| Sin backups ni recuperación | SQLite local sin política de copia; un borrado es definitivo | **Alto** |
| Sin auditoría de usuario | No se registra quién crea, mueve o elimina | **Alto** |
| Borrado físico sin papelera | Ver BUG-QA-001 | Alta |

### 5.3 Operación y escalabilidad

| Riesgo | Evidencia | Nivel |
|---|---|---|
| SQLite para multiusuario | Bloqueos de escritura y concurrencia limitada | Medio |
| Sin paginación | La tabla y el export crecen sin límite | Bajo |
| Sin monitoreo ni logs estructurados | Solo logs de Flask en consola | Medio |
| Sin control de versiones del build | No hay commit/tag identificable en la auditoría | Medio |

### 5.4 Proceso de calidad

- No existen pruebas automatizadas en el repositorio; toda la validación fue manual.
- No hay pipeline de CI ni análisis estático.
- No hay ambiente de staging separado del local.

---

## 6. Checklist de pase a producción

| Control | Estado |
|---|---|
| Casos funcionales críticos aprobados | ❌ (2 fallos Alta) |
| Sin defectos Alta/Crítica abiertos | ❌ |
| Autenticación y roles | ❌ |
| Protección CSRF | ❌ |
| Secretos fuera del código | ❌ |
| `debug=False` en producción | ❌ |
| Respaldos y restauración probados | ❌ |
| Exportación saneada | ❌ |
| Trazabilidad de movimientos | ❌ |
| Manual de operación y soporte | ⚠️ parcial (README) |

**Resultado:** 0 de 10 controles en verde y 1 parcial. El sistema no está listo para producción.

---

## 7. Plan de remediación recomendado

| Prioridad | Acción | Defecto | Esfuerzo estimado | Re-prueba |
|---|---|---|---|---|
| 1 | Bloquear borrado con movimientos o implementar baja lógica | BUG-QA-001 | 4–6 h | TC-017 + TC-016 |
| 2 | Sanear texto antes de escribir en Excel (prefijos `= + - @`) | BUG-QA-002 | 2–3 h | TC-019 + TC-018 |
| 3 | Añadir nombre normalizado con `UNIQUE` y migración de duplicados | BUG-QA-003 | 4–8 h | TC-004 + TC-003 |
| 4 | Definir cotas máximas y capturar `OverflowError` / `inf` | BUG-QA-004 | 2–3 h | TC-020 |
| 5 | Añadir autenticación, roles y CSRF | Riesgo alto | 1–2 días | Casos nuevos |
| 6 | Externalizar secreto y desactivar debug | Riesgo alto | 1 h | Smoke test |
| 7 | Migrar importes a enteros (centavos) o `DECIMAL` | Riesgo medio | 4–6 h | Regresión de KPIs y Excel |
| 8 | Respaldos automáticos de `inventario.db` | Riesgo alto | 2–4 h | Prueba de restauración |

**Estimación total del bloqueante:** 1–2 días de desarrollo y medio día de QA para
cerrar los cuatro defectos y revalidar.

---

## 8. Criterios para una nueva auditoría

Se emitirá dictamen favorable cuando:

1. Los 20 casos originales pasen, incluidos TC-004, TC-017, TC-019 y TC-020.
2. Se ejecuten al menos 6 casos nuevos de autenticación, roles, CSRF y respaldo.
3. No queden defectos Alta ni Crítica abiertos.
4. La exportación se valide con `=1+1`, `+SUM`, `-2+3`, `@SUM` y `=HYPERLINK`.
5. El borrado con historial quede bloqueado o sea lógicamente reversible.
6. `debug=False`, secreto por variable de entorno y backups verificados.

---

## 9. Recomendación final

**Para el estado actual:** usar solo en demo local, con datos ficticios y sin exposición
a red. No cargar información real de inventario.

**Para producción:** ejecutar el plan de remediación, repetir la suite completa y emitir
un nuevo informe. Con los cuatro defectos corregidos y los controles de seguridad
básicos implementados, el sistema podría alcanzar un dictamen **“Apto con reservas”**
para un equipo pequeño, manteniendo SQLite y un único nodo.

**Riesgo residual si se despliega sin cambios:** alto. La combinación de borrado
irreversible sin autenticación permite que cualquier usuario destruya el historial
completo del inventario en segundos.

---

## 10. Aprobación del informe

| Rol | Nombre | Fecha | Firma |
|---|---|---|---|
| Analista QA Junior | — | 02/12/2026 | ✅ Documento emitido |
| Líder técnico | — | Pendiente | — |
| Responsable de negocio | — | Pendiente | — |

> Este informe refleja el estado del código en la fecha indicada. Cualquier cambio
> posterior requiere una nueva ejecución de la suite y la actualización de la matriz
> de casos.
