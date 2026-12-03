# 05 – Error de instalación de software por permisos

**Síntomas:** el instalador se detiene con "No tiene permisos suficientes", "Acceso denegado",
error 1603/2503 o el botón "Instalar" aparece deshabilitado.

## Diagnóstico

1. ¿El usuario es administrador local? `whoami /groups | findstr /i admin`.
2. ¿El software requiere elevación (UAC) o instalación por política?
3. ¿Existe una versión previa instalada o restos en el registro?
4. ¿El antivirus o AppLocker bloqueó el ejecutable? Revisa el visor de eventos.
5. Verifica que el instalador esté en una ruta local (no en una unidad de red).

## Solución paso a paso

1. Guarda el instalador en `C:\Temp` y ejecútalo con **clic derecho → Ejecutar como administrador**.
2. Si el equipo está gestionado, solicita la instalación por el portal de software corporativo.
3. Para MSI, prueba: `msiexec /i "paquete.msi" /qb` desde una consola elevada.
4. Si aparece error 2503/2502: `icacls C:\Windows\Temp /grant "%USERNAME%":F` y reintenta.
5. Desinstala restos con la herramienta oficial del fabricante y limpia `%TEMP%`.
6. Comprueba que el usuario tenga escritura en `C:\Program Files` solo durante la instalación.
7. Reinicia y valida que la aplicación abre con la cuenta del usuario.

## Validación

- La aplicación inicia y el usuario puede guardar/abrir archivos.
- No hay advertencias en el visor de eventos tras el primer uso.
- Documenta versión instalada, origen del paquete y quién autorizó.

## Cuándo escalar a N2 / Seguridad

- El software no está aprobado por la política de la empresa.
- Se requiere modificar GPO, AppLocker o el servidor de despliegue (SCCM/Intune).
- El instalador proviene de una fuente no verificada o pide credenciales de dominio.
- El error persiste tras los pasos y afecta a varios equipos.

## Nota de seguridad

Nunca desactives el antivirus ni otorgues administrador permanente al usuario para
"que funcione". La elevación debe ser temporal y justificada en el ticket.
