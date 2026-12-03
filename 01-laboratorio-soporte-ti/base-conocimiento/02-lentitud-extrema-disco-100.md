# 02 – Lentitud extrema con disco al 100 %

**Síntomas:** el equipo tarda minutos en abrir el explorador, el cursor se congela y el
Administrador de tareas muestra "Disco" sostenido al 100 %. Un pico breve es normal;
es problema cuando se mantiene más de 5 minutos y bloquea el trabajo.

## Diagnóstico

1. Administrador de tareas → Rendimiento → Disco: ¿100 % constante?
2. Pestaña Procesos: ordena por "Disco" e identifica el proceso responsable.
3. `Get-Counter '\PhysicalDisk(_Total)\% Disk Time'` para confirmar en PowerShell.
4. Revisa espacio libre en C: (menos del 10 % agrava el problema).
5. Comprueba la salud del disco: `wmic diskdrive get status` o CrystalDiskInfo.

## Causas frecuentes y solución

| Causa | Acción |
|---|---|
| Windows Update / Superfetch | Esperar la instalación o detener el servicio `SysMain` |
| Antivirus escaneando | Programar el escaneo fuera del horario laboral |
| Indexación de búsqueda | Reconstruir el índice y limitar carpetas |
| Disco mecánico (HDD) degradado | Verificar SMART; proponer cambio a SSD |
| Malware / proceso desconocido | Escaneo completo y aislamiento del equipo |
| Poco espacio libre | Liberar temporales con Liberador de espacio |

## Procedimiento estándar

1. Cierra sesión y vuelve a entrar; muchos picos se normalizan.
2. Detén servicios innecesarios (`SysMain`, `Windows Search`) solo con aprobación.
3. `cleanmgr /sageset:1` y `cleanmgr /sagerun:1` para liberar espacio.
4. Desinstala software de inicio innecesario (Administrador de tareas → Inicio).
5. Actualiza controladores de almacenamiento desde el fabricante.
6. Si el disco es HDD, planifica migración a SSD con el área de infraestructura.

## Verificación y cierre

- El usuario trabaja 15 minutos sin congelamientos y el disco baja del 60 % en reposo.
- Registra el proceso causante y el cambio aplicado. Escala a N2 si SMART reporta errores,
  el 100 % persiste o se requiere reemplazo/clonación del disco.
