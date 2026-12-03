# Laboratorio de Soporte Técnico Nivel 1

## Objetivo

Simular la operación diaria de una mesa de ayuda (Service Desk) de Nivel 1: recibir
incidencias y solicitudes, clasificarlas por impacto y urgencia, resolverlas con
procedimientos documentados y escalar a Nivel 2 lo que exceda el alcance del puesto.

**Resultados esperados del laboratorio**

- Aplicar un modelo de priorización consistente (P1 a P4) con SLA medibles.
- Resolver al menos el 70 % de los tickets en primer contacto usando la base de conocimiento.
- Documentar cada caso en el registro de tickets con diagnóstico y solución.
- Ejecutar un escalamiento limpio, con evidencia y pasos ya intentados.

**Contenido del repositorio**

| Recurso | Descripción |
|---|---|
| `base-conocimiento/` | 5 guías prácticas para las incidencias más frecuentes |
| `registro-tickets-soporte.xlsx` | 15 tickets de ejemplo y hoja resumen con conteo automático |
| `manual-atencion-usuario.md` | Protocolo de saludo, diagnóstico y cierre |

---

## Clasificación de tickets y SLA

La prioridad se obtiene del cruce **Impacto** (a cuántos usuarios afecta) ×
**Urgencia** (cuánto bloquea la operación).

| Prioridad | Criterio | Ejemplos | 1.ª respuesta | Resolución objetivo |
|---|---|---|---|---|
| **P1 – Crítico** | Servicio caído para toda un área o la empresa; pérdida de datos en curso | Sin Internet en oficina, servidor de archivos caído, ransomware | 15 min | 4 h (o workaround) |
| **P2 – Alto** | Usuario o equipo clave bloqueado, sin workaround | Directivo sin correo, disco al 100 %, impresora de facturación | 30 min | 8 h laborables |
| **P3 – Medio** | Degradación con workaround disponible | Lentitud puntual, aplicación secundaria con error | 4 h | 2 días hábiles |
| **P4 – Bajo** | Solicitud o molestia menor | Instalación de software, cambio de fondo, consulta | 8 h | 5 días hábiles |

**Reglas de prioridad**

- Un P1 se comunica de inmediato al supervisor; no se espera a terminar el diagnóstico.
- Si el impacto crece durante la atención, se re-clasifica el ticket y se avisa al usuario.
- El reloj de SLA corre en horario laboral (L-V, 08:00–18:00) salvo P1, que es 24/7.
- Un ticket sin respuesta del usuario por 3 días hábiles pasa a "En espera de usuario".

---

## Flujo de escalamiento a Nivel 2

```
Usuario reporta
      │
      ▼
[N1] Registro y clasificación (P1–P4)
      │
      ▼
[N1] Diagnóstico + búsqueda en base de conocimiento
      │
      ├── Resuelto ──► Documentar solución ──► Cerrar con confirmación
      │
      └── No resuelto en 30 min (P1: 15 min)
                │
                ▼
        [N1] ¿Está dentro de mi alcance?
                │
        No ─────┴───── Sí, pero requiere especialista
                │
                ▼
      [N1 → N2] Escalar con evidencia
                │
                ▼
      [N2] Accepta, diagnostica y devuelve o resuelve
                │
                ▼
      [N1] Informa al usuario y cierra el ticket
```

**Se escala a N2 cuando:**

1. Se agota el procedimiento de la base de conocimiento sin resultado.
2. Se supera el tiempo de diagnóstico (30 min; 15 min en P1).
3. Se requiere acceso que N1 no posee (administrador de dominio, servidor, firewall).
4. Hay sospecha de fallo hardware, corrupción de datos o incidente de seguridad.
5. El usuario es directivo o el servicio es crítico para el negocio.

**Contenido mínimo del escalamiento**

- ID del ticket, usuario, equipo y ubicación.
- Descripción del problema y mensaje de error exacto (captura adjunta).
- Pasos realizados y resultado de cada uno.
- Hipótesis del técnico N1 y urgencia del usuario.
- Fecha y hora del escalamiento.

**Regla de oro:** N1 conserva la propiedad del ticket. El usuario recibe una
actualización aunque N2 aún no haya respondido.
