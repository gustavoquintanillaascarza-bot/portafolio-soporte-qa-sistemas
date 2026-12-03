# Auditoría QA — Sistema de Gestión de Inventario

**Proyecto auditado:** `02-sistema-inventario-sql` (Flask + SQLite3 + openpyxl)
**Tipo de auditoría:** Pruebas manuales y funcionales de caja negra con inspección de código
**Fecha de ejecución:** 02/12/2026
**Auditor:** Analista QA Junior
**Versión evaluada:** build local sin control de versiones (estado del 02/12/2026)
**Código fuente:** solo lectura — **no se modificó ningún archivo del sistema auditado**

---

## 1. Resumen ejecutivo

Se auditó el Sistema de Gestión de Inventario en cinco frentes: CRUD de productos,
registro de movimientos, integridad de la base de datos, validaciones de negocio y
exportación a Excel, además del renderizado de la interfaz.

Se diseñaron y ejecutaron **20 casos de prueba**: **16 aprobados (80 %)** y **4 fallidos (20 %)**.
Los cuatro fallos se consolidaron en **4 defectos**: 2 de severidad **Alta** y 2 de
severidad **Media**. No se identificaron defectos de severidad Crítica.

Los hallazgos de mayor riesgo son la **eliminación irreversible del historial de
movimientos** al borrar un producto y la **inyección de fórmulas en el archivo Excel**
exportado. Ambos impiden recomendar el pase a producción en el estado actual.

**Dictamen:** ❌ **NO APTO para producción**. Apto únicamente para demo controlada y
entorno local. Requiere corrección de los defectos Alta y una ronda de re-pruebas.

| Métrica | Valor |
|---|---|
| Casos de prueba ejecutados | 20 |
| Casos aprobados | 16 (80 %) |
| Casos fallidos | 4 (20 %) |
| Defectos abiertos | 4 |
| Defectos Alta / Media / Crítica | 2 / 2 / 0 |
| Módulos cubiertos | 5 |
| Cobertura de requisitos funcionales | 100 % de los declarados en el README |

---

## 2. Alcance probado

| Área | Qué se verificó | Casos | Resultado |
|---|---|---|---|
| CRUD de productos | Listado, alta, duplicados, borrado y reflejo en KPIs | TC-001 a TC-009, TC-016, TC-017 | 8/10 |
| Movimientos | Entradas, salidas, stock resultante, límites y tipos inválidos | TC-010 a TC-015 | 6/6 |
| Integridad de base de datos | FK, `CHECK`, trigger anti-stock negativo, cascada de borrado | TC-012, TC-013, TC-017 | 2/3 |
| Validaciones de negocio | Precio, stock, nombre, cantidades, límites numéricos | TC-005 a TC-009, TC-014, TC-020 | 6/7 |
| Exportación Excel | Estructura, fórmulas, formato y saneamiento de datos | TC-018, TC-019 | 1/2 |
| Interfaz | Render de KPIs, gráfico, tabla y alertas visuales | TC-001 | 1/1 |

**Fuera de alcance:** autenticación y autorización, pruebas de carga, seguridad web
ofensiva (pentest), accesibilidad WCAG, compatibilidad multinavegador exhaustiva,
copias de seguridad y despliegue en producción.

---

## 3. Entorno de pruebas

| Componente | Detalle |
|---|---|
| Sistema operativo | Windows 11 (10.0.26300) |
| Python | 3.14.3 |
| Flask | 3.1.3 |
| openpyxl | 3.1.5 |
| SQLite | 3.50.4 |
| Cliente HTTP | `Flask test_client` y peticiones HTTP reales en `127.0.0.1:5055` |
| Navegador | Chromium estable (render de la UI y DevTools) |
| Datos base | 4 categorías, 12 productos, 15 movimientos |
| Valor inicial del inventario | $24,845.42 |
| Alertas de stock bajo iniciales | 2 (SSD NVMe 1TB y Docking station USB-C) |

Las pruebas destructivas se ejecutaron sobre una **copia temporal** del proyecto para
no alterar `inventario.db` ni el código original.

---

## 4. Resultados por módulo

| Módulo | Casos | Aprobados | Fallidos | % Aprobación |
|---|---|---|---|---|
| Interfaz | 1 | 1 | 0 | 100 % |
| Productos | 10 | 8 | 2 | 80 % |
| Movimientos | 6 | 6 | 0 | 100 % |
| Exportación Excel | 2 | 1 | 1 | 50 % |
| Validaciones | 1 | 0 | 1 | 0 % |
| **Total** | **20** | **16** | **4** | **80 %** |

Por tipo de prueba: **Positivo 6/6**, **Negativo 5/7**, **Valor Borde 5/7**.

---

## 5. Defectos detectados

| ID | Título | Severidad | Prioridad | Caso |
|---|---|---|---|---|
| BUG-QA-001 | Borrado en cascada destruye el historial de movimientos | Alta | Alta | TC-017 |
| BUG-QA-002 | Inyección de fórmulas en el Excel exportado | Alta | Alta | TC-019 |
| BUG-QA-003 | Duplicados con acentos evaden la validación y no hay UNIQUE en BD | Media | Media | TC-004 |
| BUG-QA-004 | Sin límites numéricos máximos: `OverflowError` y HTTP 500 | Media | Media | TC-020 |

El detalle completo, pasos de reproducción y sugerencias técnicas está en
`03-reporte-de-bugs.md`.

---

## 6. Fortalezas observadas

- Validaciones de backend sólidas para el flujo principal: precio, stock, cantidades y
  salidas mayores al stock se rechazan con mensajes claros.
- Uso correcto de consultas parametrizadas, lo que descarta inyección SQL en los flujos
  probados.
- El trigger `trg_salida_sin_stock` actúa como segunda barrera de integridad.
- Jinja2 escapa automáticamente los valores mostrados en la interfaz (XSS mitigado en HTML).
- La exportación genera fórmulas reales y formato condicional, no valores quemados.
- Interfaz responsiva, con estados visuales de stock bajo y mensajes flash diferenciados.

---

## 7. Entregables de la auditoría

| Archivo | Contenido |
|---|---|
| `README.md` | Este resumen ejecutivo |
| `01-plan-de-pruebas.md` | Estrategia, tipos, criterios de entrada/salida y trazabilidad |
| `02-matriz-casos-de-prueba.xlsx` | 20 casos detallados + dashboard con fórmulas |
| `03-reporte-de-bugs.md` | 4 defectos con reproducción y sugerencia técnica |
| `04-informe-final-calidad.md` | Dictamen, riesgos y recomendación de release |

---

## 8. Conclusión

El sistema demuestra un flujo funcional correcto y una buena base de validaciones, pero
los dos defectos de severidad Alta afectan la **trazabilidad del inventario** y la
**seguridad del reporte entregado a negocio**. Con 80 % de aprobación y 4 defectos
abiertos, no se cumple el criterio de salida definido (100 % de casos Alta/Crítica
aprobados y 0 defectos Alta abiertos).

Se recomienda corregir, ejecutar las pruebas de regresión indicadas y volver a auditar
antes de cualquier despliegue.
