# 03 – Impresora de red no responde

**Síntomas:** el trabajo queda en cola, "Error al imprimir", o la impresora aparece "Sin conexión". Puede afectar a un usuario o a toda un área.

## Diagnóstico rápido

1. ¿La impresora está encendida y sin luces de error? Revisa papel y tóner.
2. ¿Otros usuarios imprimen en el mismo equipo? Si sí, el problema es del puesto.
3. Imprime la página de configuración de red desde el panel y anota su IP.
4. `ping <IP_impresora>` → si no responde, es problema de red o de la impresora.
5. Abre `http://<IP_impresora>` para comprobar el panel web.

## Solución por escenario

**Solo un usuario afectado**
1. Panel de control → Dispositivos → Impresoras → quitar el trabajo atascado.
2. Reinicia el servicio "Cola de impresión" (`services.msc`).
3. Elimina la impresora y vuelve a agregarla por IP.
4. `printui /s /t2` para limpiar controladores antiguos.

**Toda un área afectada**
1. Verifica que el switch/puerto de red de la impresora tenga enlace.
2. Reinicia la impresora (apagar 30 s, encender) y espera 2 minutos.
3. Confirma que conserva la IP (reserva DHCP o IP fija).
4. Revisa el servidor de impresión si la cola es compartida.

**Error de controlador:** descarga el driver del fabricante para el modelo exacto y la versión de Windows; instala como administrador y prueba con la cuenta del usuario.

## Verificación

- Imprime una página de prueba y un documento real del usuario.
- Confirma que la cola queda vacía y sin documentos en error.
- Registra IP, modelo y acción aplicada en el ticket.

## Escalar a N2

- La impresora no responde a ping tras reinicio y cambio de puerto.
- Hay error de hardware (atasco interno, fusor, tóner no reconocido).
- Se requiere abrir puertos, VLAN de impresión o tocar el servidor de colas.
- Es la impresora de facturación o recepción (impacto P2).
