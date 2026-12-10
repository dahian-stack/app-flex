# Entrega final · App MEDIAPRO (Flet)

Esta rama agrega el **modo sin conexión con SQLite**, el **indicador de estado**,
los **reportes exportables** y el **monitoreo con Sentry y Better Stack**.
La app sigue apuntando a la API en producción por HTTPS:

    https://imagenescreativas.online/api/v1

## 1. Modo sin conexión (SQLite)

Archivos nuevos:

| Archivo | Para que sirve |
|---------|----------------|
| services/db_local.py | Base SQLite local: tabla cache y tabla meta |
| services/conexion.py | Sabe si hay internet y si la API responde |
| services/sync_service.py | Descarga producciones y clientes y actualiza la copia local |

Como funciona:

1. Al iniciar sesion, la app descarga producciones y clientes y los guarda en
   mediapro.db, dentro del almacenamiento propio de la aplicacion.
2. Si se cae la conexion, los listados leen la copia local en lugar de fallar.
3. Cada 20 segundos la app prueba si la API responde. Al recuperar la conexion
   vuelve a sincronizar sola.
4. En la barra superior se ve el estado: **En línea** o **Sin conexión**, con la
   fecha y hora de la ultima sincronizacion.
5. Al cerrar sesion (o si el token vence) se borra la copia local, para no dejar
   datos del usuario en el telefono.

### Escrituras sin conexion (opcional, no implementado)

El punto opcional del instructivo (crear o editar sin conexion y enviar despues)
no se implemento: la app solo cachea lectura. Si mas adelante se agrega una cola
de pendientes, la politica recomendada para conflictos es: gana siempre la
version del servidor y el cambio local se descarta avisando al usuario, porque
la API no tiene control de versiones por registro. Se documenta aqui para que
quede claro el comportamiento actual: sin conexion la app permite consultar,
no escribir.

## 2. Sesion

- Token guardado en SharedPreferences (sesion_local.py).
- Si la API responde 401, la app avisa, borra el token y la base local y vuelve
  al inicio de sesion sin cerrarse.
- Cerrar sesion llama a POST /logout, que revoca el token en el servidor, y
  despues borra todo lo local.

## 3. Reportes exportables

Pantalla nueva **Reportes** (solo administradores), en el menu lateral:

- Filtros: desde, hasta, estado y cliente.
- Boton DESCARGAR EXCEL y boton DESCARGAR PDF.
- El archivo lo genera Laravel y la app lo descarga con el token y lo guarda en
  la carpeta reportes del almacenamiento de la app.

Endpoints que usa (ver el repo laravel-desempe-o):

    GET /api/v1/reportes/producciones/excel
    GET /api/v1/reportes/producciones/pdf

## 4. Monitoreo

En config.py:

    SENTRY_DSN = "https://...@sentry.io/..."
    BETTERSTACK_SOURCE_TOKEN = "..."

- Sentry recibe las excepciones de red y los errores 5xx de la API.
- Better Stack recibe una linea JSON por cada error (mensaje, metodo, ruta,
  status y release).

Si se dejan vacios, la app funciona igual y no envia nada.

## 5. Instalar dependencias y probar

    pip install -r requirements.txt      # si usas requirements
    pip install "flet[all]==1.1.4" sentry-sdk
    flet run

## 6. APK

El workflow .github/workflows/apk.yml ya compila el APK en GitHub Actions.
La version del proyecto subio a 1.2.0 y se agrego sentry-sdk a pyproject.toml,
que es lo que lee flet build. Al publicar la Release, subir el .apk generado.
