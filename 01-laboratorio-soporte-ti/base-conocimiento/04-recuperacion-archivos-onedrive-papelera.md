# 04 – Recuperación de archivos en OneDrive y Papelera

**Síntomas:** el usuario eliminó un archivo, sobrescribió una versión o perdió un documento que "estaba en OneDrive". Actúa rápido: la retención por defecto es de 30 días.

## Antes de empezar

- Confirma la cuenta con la que el usuario inició sesión (personal vs. corporativa).
- Identifica nombre exacto del archivo, ubicación y fecha aproximada de pérdida.
- Pregunta si el archivo estaba **sincronizado** o solo guardado localmente.

## Ruta 1 — Papelera de reciclaje de OneDrive (web)

1. Entra a `onedrive.com` con la cuenta del usuario.
2. Panel izquierdo → **Papelera de reciclaje**.
3. Busca por nombre, selecciona y pulsa **Restaurar**.
4. El archivo vuelve a su ubicación original; verifica con el usuario.

## Ruta 2 — Historial de versiones

1. En OneDrive o SharePoint, clic derecho sobre el archivo → **Historial de versiones**.
2. Elige la versión anterior a la pérdida y usa **Restaurar**.
3. Si se perdió un archivo completo, revisa la papelera de la biblioteca de SharePoint (segunda papelera, accesible solo para administradores).

## Ruta 3 — Archivos locales y copias

1. Papelera de reciclaje de Windows (`shell:RecycleBinFolder`).
2. Revisa `C:\Users\<usuario>\OneDrive\` y la carpeta "Archivos locales".
3. Busca con `Get-ChildItem -Recurse -Filter "*nombre*"` en el perfil.
4. Consulta "Restaurar archivos de tu PC" solo si existe historial de archivos activo.

## Si nada funciona

- Abre caso en Microsoft 365 con la cuenta corporativa (segunda papelera / eDiscovery).
- Comunica al usuario el plazo realista, conserva la evidencia y nunca prometas recuperación garantizada tras 30 días.

## Buenas prácticas para el cierre

- Recuerda activar la **sincronización** de carpetas y el historial de archivos.
- Documenta en el ticket: ruta usada, versión restaurada y fecha.
- Si la pérdida fue por ransomware, escala a seguridad de inmediato (P1).
