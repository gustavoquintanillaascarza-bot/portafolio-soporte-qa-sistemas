# 01 – Sin acceso a Internet / Wi-Fi en Windows

**Síntomas:** el equipo muestra "Sin Internet" o una red con triángulo amarillo; otras
personas de la misma oficina navegan con normalidad.

**Datos a recoger antes de tocar nada**
- ¿Falla solo este equipo o también otros? ¿Por cable o por Wi-Fi?
- ¿Ocurrió tras una actualización, cambio de contraseña o mudanza de puesto?
- Anota el mensaje exacto y el nombre de la red.

## Diagnóstico (5 minutos)

1. `ipconfig` → ¿hay dirección IP válida o aparece `169.254.x.x` (APIPA)?
2. `ping 127.0.0.1` → descarta que la pila TCP/IP esté rota.
3. `ping 8.8.8.8` → si responde, hay red pero falla el DNS.
4. `nslookup google.com` → confirma si el DNS resuelve.
5. Revisa si el adaptador está deshabilitado o en modo avión.

## Solución paso a paso

1. Desactiva y reactiva el adaptador (Configuración → Red → Adaptador).
2. `ipconfig /release` seguido de `ipconfig /renew`.
3. `ipconfig /flushdns`.
4. Reinicia el router/switch del puesto solo si afecta a más equipos.
5. "Olvidar" la red Wi-Fi y volver a conectarse con la contraseña vigente.
6. `netsh winsock reset` y reinicia (requiere permisos de administrador).
7. Verifica proxy: Configuración → Red → Proxy (debe estar en automático).

## Verificación

- Navega a dos sitios distintos y confirma que carga sin caché.
- `ping 8.8.8.8` y `nslookup google.com` deben responder sin errores.
- Documenta en el ticket la IP obtenida y la hora de restablecimiento.

## Cuándo escalar a N2

- El fallo afecta a toda la oficina o al enlace del proveedor.
- Hay IP fija duplicada o el DHCP del servidor no entrega direcciones.
- El adaptador no aparece en el Administrador de dispositivos.
- Se sospecha bloqueo de firewall, VLAN o política de red.
