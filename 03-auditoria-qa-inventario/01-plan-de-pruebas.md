# 01 — Plan de Pruebas

**Proyecto:** Sistema de Gestión de Inventario (Flask + SQLite3 + openpyxl)
**Auditoría:** QA funcional y manual · **Fecha:** 02/12/2026
**Documento base:** `02-sistema-inventario-sql/README.md`

---

## 1. Objetivo

Verificar que el sistema cumple los requisitos funcionales declarados —CRUD de
productos, registro de movimientos con actualización automática de stock, validaciones
de negocio y exportación a Excel— y que la base de datos preserva la integridad
referencial y los límites definidos.

**Objetivos específicos**

1. Confirmar el flujo feliz de alta de productos, entradas, salidas y borrado.
2. Comprobar que los datos inválidos se rechazan con mensajes claros y sin efectos
   secundarios en la base de datos.
3. Verificar la integridad relacional ante operaciones destructivas.
4. Validar el contenido, las fórmulas y la seguridad del reporte `.xlsx`.
5. Evaluar el renderizado de la interfaz y la coherencia de los KPIs.

---

## 2. Alcance

### Incluido

- Listado y KPIs del panel principal.
- Alta, duplicados y borrado de productos.
- Movimientos de entrada y salida; cálculo de stock.
- Reglas: precio > 0, stock ≥ 0, cantidad > 0, salida ≤ stock.
- Integridad: FK, `CHECK`, trigger, `ON DELETE CASCADE` / `RESTRICT`.
- Exportación Excel: estructura, fórmulas, formato y saneamiento de texto.
- Interfaz: tarjetas, gráfico, tabla, alertas y mensajes.

### Excluido

- Autenticación, autorización y gestión de sesiones.
- Pruebas de performance, concurrencia y volumen.
- Pentest, análisis de dependencias y revisión criptográfica.
- Accesibilidad, internacionalización y compatibilidad móvil profunda.
- Infraestructura, backups y despliegue.

---

## 3. Estrategia de testing

Se aplicó una estrategia **funcional de caja negra**, complementada con **inspección
estática del código** para los caminos difíciles de alcanzar desde la UI (por ejemplo,
peticiones POST manipuladas y borrado en cascada). Las pruebas se ejecutaron sobre una
copia temporal del proyecto para aislar los datos.

**Enfoque por capas**

1. **Humo:** la aplicación inicia, la base se siembra y el panel responde 200.
2. **Funcional:** recorridos completos de alta, movimiento y borrado.
3. **Negativo:** entradas inválidas y peticiones manipuladas fuera del formulario.
4. **Valores límite:** 0, negativos, igualdad salida = stock, cadenas vacías y enteros enormes.
5. **Integridad:** verificación directa en SQLite tras cada operación destructiva.
6. **Exportación:** apertura programática del `.xlsx` para inspeccionar celdas y fórmulas.

**Técnicas de diseño**

| Técnica | Aplicación |
|---|---|
| Partición de equivalencia | Precios válidos/inválidos, tipos de movimiento, nombres válidos/vacíos |
| Análisis de valores límite | Precio 0, stock −1, cantidad 0, salida = stock, 10²⁵ unidades |
| Pruebas negativas | Duplicados, tipo inválido, salida excesiva, campos vacíos |
| Pruebas de integridad referencial | Borrado de producto con movimientos, FK y cascada |
| Inspección estática | `lower()` de SQLite, ausencia de `UNIQUE`, escritura directa en Excel |

---

## 4. Tipos de prueba ejecutados

| Tipo | Descripción | Casos |
|---|---|---|
| Caja negra funcional | Flujos normales desde la UI/HTTP sin conocer la implementación | TC-001, TC-002, TC-010, TC-011, TC-016, TC-018 |
| Pruebas negativas | Entradas prohibidas que deben rechazarse con mensaje claro | TC-003, TC-004, TC-006, TC-013, TC-015, TC-017, TC-019 |
| Valores límite | Bordes exactos de las reglas de negocio | TC-005, TC-007, TC-008, TC-009, TC-012, TC-014, TC-020 |
| Integridad referencial | FK, cascada, trigger y consistencia del stock | TC-012, TC-013, TC-017 |
| Seguridad de datos de salida | Inyección de fórmulas en el Excel exportado | TC-019 |
| Interfaz / usabilidad básica | Render de KPIs, gráfico, alertas y mensajes flash | TC-001 |

**Distribución:** 6 positivos, 7 negativos y 7 de valor borde.

---

## 5. Entorno y datos de prueba

| Elemento | Configuración |
|---|---|
| SO | Windows 11 (10.0.26300) |
| Python / Flask / openpyxl / SQLite | 3.14.3 / 3.1.3 / 3.1.5 / 3.50.4 |
| Ejecución | Servidor local `127.0.0.1:5055` y `Flask test_client` |
| Base de datos | `inventario.db` sembrada: 4 categorías, 12 productos, 15 movimientos |
| Valor base | $24,845.42 · 2 alertas de stock bajo |
| Aislamiento | Copia del proyecto en directorio temporal para pruebas destructivas |

**Datos de prueba principales**

- Producto válido: `Monitor Portátil 15.6"`, Monitores, $199.90, stock 5, mínimo 2.
- Duplicado exacto: `teclado mecánico rgb` (existente: `Teclado mecánico RGB`).
- Duplicado con acentos: `Ratón óptico` vs. `RATÓN ÓPTICO`.
- Movimiento válido: entrada 10 / salida 5 sobre productos con stock suficiente.
- Salida límite: cantidad igual al stock disponible.
- Salida inválida: cantidad = stock + 1.
- Entrada maliciosa para Excel: nombre de producto `=1+1`.
- Entero extremo: stock `10000000000000000000000000` (10²⁵).

---

## 6. Criterios de entrada

Se consideró apto el inicio de la ejecución cuando:

- [x] La aplicación arranca sin errores de sintaxis (`python -m py_compile app.py`).
- [x] `inventario.db` se crea automáticamente con el esquema y las semillas.
- [x] El panel principal responde HTTP 200.
- [x] Existe una copia aislada para pruebas destructivas.
- [x] El entorno de dependencias está instalado (Flask, openpyxl).
- [x] La matriz de casos está aprobada y los datos de prueba definidos.

---

## 7. Criterios de salida

| Criterio | Umbral | Resultado | Cumple |
|---|---|---|---|
| Casos ejecutados | 100 % planificados | 20/20 | ✅ |
| Aprobación global | ≥ 95 % | 80 % | ❌ |
| Casos Alta/Crítica aprobados | 100 % | TC-017 y TC-019 fallidos | ❌ |
| Defectos Críticos abiertos | 0 | 0 | ✅ |
| Defectos Alta abiertos | 0 | 2 | ❌ |
| Exportación Excel validada | Estructura, fórmulas y saneamiento | Falla saneamiento | ❌ |

**Resultado del gate:** no superado. La auditoría cierra con dictamen **NO APTO para
producción**.

---

## 8. Criterios de suspensión

Se suspendería la ejecución si:

- La aplicación no inicia o la base de datos no se puede crear.
- Se corrompe la base de datos de prueba sin posibilidad de restaurarla.
- Un defecto bloqueante impide ejecutar más del 30 % de los casos.
- El entorno pierde dependencias críticas (Flask u openpyxl).

No fue necesario aplicar suspensión durante esta ronda.

---

## 9. Gestión de defectos

**Severidad**

| Nivel | Definición |
|---|---|
| Crítica | Pérdida total de servicio o de datos sin workaround |
| Alta | Pérdida de datos, riesgo de seguridad o función clave incorrecta |
| Media | Comportamiento erróneo con workaround o impacto limitado |
| Baja | Detalle cosmético o mejora menor |

**Prioridad**: Alta (corregir antes del release), Media (siguiente iteración),
Baja (backlog).

Cada defecto se documenta con ID, pasos de reproducción, resultado actual, resultado
esperado, evidencia técnica y caso de prueba asociado. El ciclo de vida es:
`Nuevo → Confirmado → En corrección → Listo para re-prueba → Cerrado / Reabierto`.

---

## 10. Matriz de trazabilidad

| Requisito del sistema | Casos |
|---|---|
| Listar productos y KPIs | TC-001 |
| Crear producto | TC-002 |
| Evitar duplicados | TC-003, TC-004 |
| Validar precio | TC-005, TC-006 |
| Validar stock y mínimo | TC-007 |
| Validar nombre | TC-008, TC-009 |
| Registrar entrada | TC-010 |
| Registrar salida | TC-011 |
| Impedir stock negativo | TC-012, TC-013 |
| Validar cantidad y tipo | TC-014, TC-015 |
| Eliminar producto | TC-016, TC-017 |
| Exportar Excel con fórmulas | TC-018 |
| Seguridad del Excel | TC-019 |
| Límites numéricos | TC-020 |

---

## 11. Ejecución y resultados

| Bloque | Fecha | Casos | Aprobados | Fallidos |
|---|---|---|---|---|
| Preparación y humo | 02/12/2026 | TC-001 | 1 | 0 |
| Productos | 02/12/2026 | TC-002–TC-009, TC-016–TC-017 | 8 | 2 |
| Movimientos | 02/12/2026 | TC-010–TC-015 | 6 | 0 |
| Exportación y límites | 02/12/2026 | TC-018–TC-020 | 1 | 2 |
| **Total** | | **20** | **16** | **4** |

La evidencia detallada por caso está en `02-matriz-casos-de-prueba.xlsx`.

---

## 12. Riesgos y supuestos

- **Supuesto:** el sistema se usa en un entorno local de un solo usuario; no se evalúa
  concurrencia real.
- **Riesgo:** los datos de prueba no representan volumen de producción (12 productos).
- **Riesgo:** la UI depende de CDN externos (Tailwind y Chart.js); sin Internet el
  diseño y el gráfico no cargan. No se probó offline.
- **Riesgo:** no existe autenticación; cualquiera con acceso a la URL puede borrar datos.
  Queda fuera del alcance funcional, pero se reporta en el informe final.
- **Restricción:** el código auditado no se modificó; las correcciones propuestas son
  recomendaciones para el equipo de desarrollo.
