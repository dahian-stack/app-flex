# MEDIAPRO Móvil (app_flex)

App móvil hecha con **Flet** (Python) para el sistema **MEDIAPRO** (gestión de producciones audiovisuales).
No tiene base de datos propia: consume la **API v1** del proyecto Laravel que está en producción, así que
lo que se crea en el móvil se ve en la web, y al revés.

- API en producción: https://imagenescreativas.online
- Proyecto web / API (Laravel): https://github.com/dahian-stack/laravel-desempe-o
- Video de explicación desempeño: https://drive.google.com/file/d/1u03Px9D9qgzyckEVamP81htXQyq9q3-s/view?usp=drivesdk
- Video de explicación desempeño: https://drive.google.com/file/d/1AlIhXjv2ZnyvAfecfHCwPC-ne5QGhFK1/view?usp=drivesdk

## Funcionalidades

- **Registro** de nuevos usuarios (rol cliente), con aceptación de Términos y Política de Privacidad.
- **Inicio y cierre de sesión** con token (la sesión se mantiene al cerrar y reabrir la app).
- **Menú lateral según el rol** (admin / cliente).
- **Producciones**: listado con paginación, búsqueda, filtros por cliente y estado, columnas ordenables; crear, editar y eliminar con validaciones y diálogos de confirmación.
- **Planes de rodaje** (admin): CRUD con selector de fecha y hora, filtros por producción y fecha.
- **Clientes** (entidad de clasificación): crear, editar y eliminar, con gráfico de producciones por cliente.
- **Dashboard** con totales y tres gráficos (PieChart, BarChart y LineChart).
- **Alertas** (regla de negocio): producciones con el presupuesto cerca del límite (90 % o más), excedido, o con la fecha de fin vencida sin estar finalizadas.
- **Departamentos de Colombia**: API pública consumida a través de la API del proyecto, no directamente.
- **Tema claro y oscuro** intercambiables.

## Requisitos

- Python 3.10 o superior
- Flet 1.1.4 y flet-charts (se instalan con los comandos de abajo)
- Conexión a internet (la app consume la API en producción)

## Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/dahian-stack/app-flex.git
cd app-flex

# 2. Crear y activar un entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 3. Instalar las dependencias
pip install "flet[all]==1.1.4"
pip install flet-charts==1.1.4  # solo si tu instalación no lo incluyó
```

## Configuración de la URL de la API

Toda la configuración está en **`config.py`**. La URL base se escribe **una sola vez** y las pantallas
no la repiten:

```python
BASE_URL = "https://imagenescreativas.online/api/v1"   # URL base de la API
DEVICE_NAME = "app_flet_mediapro"                      # nombre con el que se crea el token
TIMEOUT = 15                                           # segundos de espera por petición
```

Para probar contra una API local (solo en desarrollo), cambia `BASE_URL`:

- Escritorio: `http://127.0.0.1:8000/api/v1`
- Emulador de Android: `http://10.0.2.2:8000/api/v1`

## Ejecución

```bash
flet run                 # ventana de escritorio
flet run --web           # en el navegador
flet run --android       # en el celular, con la app "Flet" instalada y en la misma red WiFi
```

## Generar el APK

El APK se genera automáticamente con **GitHub Actions** (archivo `.github/workflows/apk.yml`):

1. Haz `git push` a la rama `main`.
2. En GitHub, pestaña **Actions**, abre la última ejecución de "Build APK" (tarda unos 8 minutos).
3. Baja el archivo **app-apk** de la sección **Artifacts**, descomprímelo e instala el `.apk` en el celular
   (Android pedirá permiso para instalar apps de fuentes desconocidas).

También se puede compilar de forma local con `flet build apk`, pero necesita Flutter, el SDK de Android,
varios GB de disco y bastante memoria RAM; por eso se recomienda GitHub Actions.

## Usuarios de prueba

Son los mismos del proyecto Laravel (ver su README). También puedes crear una cuenta nueva desde
**Regístrate aquí**, que siempre tiene rol cliente.

| Rol     | Correo                  | Contraseña |
|---------|-------------------------|------------|
| Admin   | kdzapata17@gmail.com    | mediapro   |
| Cliente | yuki.susuya8@gmail.com  | holaaaaaa  |

## Estructura del proyecto

```
app_flex/
├── main.py                  # punto de entrada, menú y navegación
├── config.py                # URL base de la API y configuración general
├── models.py                # clases de datos (Cliente, Produccion, PlanRodaje)
├── validators.py            # validaciones de texto, números y fechas
├── pyproject.toml           # dependencias para el APK
├── assets/                  # logo
├── .github/workflows/       # build del APK con GitHub Actions
├── services/
│   ├── api_client.py        # cliente HTTP central (URL, token, errores)
│   ├── sesion_local.py      # guarda el token en el dispositivo
│   ├── producciones_service.py
│   ├── clientes_service.py
│   ├── planes_service.py
│   ├── dashboard_service.py
│   └── departamentos_service.py
└── ui/
    ├── theme.py             # tema claro y oscuro
    ├── components.py        # controles reutilizables
    └── screens/             # login, registro, dashboard, producciones,
                             # formulario de producción, planes de rodaje,
                             # clientes, alertas y departamentos
```

La app separa la **interfaz** (`ui/`), los **servicios que consumen la API** (`services/`) y los
**modelos de datos** (`models.py`), siguiendo el patrón MVC adaptado a Flet.

## Endpoints de la API que usa la app

| Método | Ruta | Uso |
|--------|------|-----|
| POST | `/login`, `/register`, `/logout` | Sesión y registro |
| GET | `/me` | Restaurar la sesión |
| GET, POST, PUT, DELETE | `/producciones` | Producciones (admin) |
| GET | `/mis-producciones` | Producciones del cliente |
| GET, POST, PUT, DELETE | `/clientes` | Clientes (admin) |
| GET, POST, PUT, DELETE | `/planes-rodaje` | Planes de rodaje (admin) |
| GET | `/dashboard/resumen` | Totales del dashboard (admin) |
| GET | `/departamentos` | Departamentos de Colombia |

## Manejo de errores de la API

| Respuesta | Qué hace la app |
|-----------|-----------------|
| 401 | El token no es válido o venció: vuelve al inicio de sesión |
| 403 | Sin permiso: muestra un aviso y no ofrece esa acción |
| 422 | Errores de validación: muestra el mensaje bajo cada campo |
| Sin conexión / servidor caído | Muestra un aviso con botón **Reintentar**, sin cerrarse |

## Limitaciones conocidas

- La API no tiene rutas de **localizaciones** ni de **personal**; en el formulario de planes de rodaje esas
  listas salen de las que ya aparecen en planes existentes.
- Ordenar columnas en las tablas afecta a las filas de la **página actual** (la API no ordena).
- Las **alertas** se calculan en la app con los datos de las producciones; no se guardan en la API.
- El token se guarda en el almacenamiento local del dispositivo **sin cifrar**.
=======
Aplicación móvil y de escritorio desarrollada con **Python y Flet** para consumir la API REST V2 del sistema MEDIAPRO (Laravel).

## Conexión con la API

La URL base se configura en `config.py`.

Para pruebas locales con Laravel:
```python
BASE_URL = "http://127.0.0.1:8000/api/v2"
```

Para ejecutar la aplicación contra el servidor publicado:
```python
BASE_URL = "https://imagenescreativas.online/api/v2"
```

Antes de generar o distribuir una versión final, cambia `BASE_URL` a la URL de producción. No publiques credenciales, tokens ni archivos de caché local.

## Funcionalidades

- Inicio y cierre de sesión mediante tokens de Sanctum.
- Registro de usuarios con aceptación de términos y política de privacidad.
- Menú adaptado al rol del usuario (administrador o cliente).
- Dashboard con indicadores y gráficos.
- Producciones: consulta, búsqueda, filtros, paginación y operaciones CRUD para administradores.
- Clientes: consulta, búsqueda, paginación, operaciones CRUD y gráfico de producciones por cliente.
- Planes de rodaje: consulta, filtros, paginación y operaciones CRUD.
- Alertas basadas en presupuesto de las producciones.
- Consulta de departamentos de Colombia.
- Preferencia de tema claro/oscuro.
- Caché local SQLite por usuario para consultas GET y soporte de lectura sin conexión.

## Estructura principal

- `main.py`: arranque, sesión y navegación.
- `config.py`: URL y parámetros de conexión.
- `models.py`: modelos y transformación de respuestas JSON.
- `services/`: cliente HTTP, autenticación, caché y servicios por entidad.
- `ui/screens/`: pantallas de la aplicación.
- `ui/components.py` y `ui/theme.py`: componentes y tema visual.
- `assets/`: recursos gráficos.

## Requisitos

- Python 3.10 o superior.
- Dependencias definidas en `pyproject.toml`.

Instalación:
```powershell
python -m pip install -e .
```

Ejecución:
```powershell
flet run
```

Mantén el servidor Laravel activo cuando `BASE_URL` apunte a `127.0.0.1`:
```powershell
cd C:\wamp64\www\mi-proyecto
php artisan serve
```

## Seguridad y distribución

- No incluyas `.venv`, `.git`, `__pycache__`, bases SQLite ni tokens en el paquete.
- Usa cuentas de prueba para demostraciones.
- La app móvil no mantiene una base de datos de negocio propia; SQLite se utiliza solamente para caché local.

## Módulos CRUD adicionales (API V2)

La aplicación incluye módulos administrativos para:

- Localizaciones (`/localizaciones`)
- Personal (`/personal`)
- Escenas (`/escenas`)
- Equipos técnicos (`/equipos-tecnicos`)

Estos módulos permiten consultar, buscar, paginar, crear, editar y eliminar registros. El servicio compartido normaliza tanto la paginación `meta` de los catálogos como `pagination` del endpoint de escenas.

Los cuatro módulos aparecen en el menú de administrador. La API V2 exige rol administrador para estas operaciones.


## Módulos de recursos (API V2)

La aplicación organiza los recursos en servicios y pantallas independientes:
- Localizaciones: `localizaciones_service.py` / `localizaciones_screen.py`
- Personal: `personal_service.py` / `personal_screen.py`
- Escenas: `escenas_service.py` / `escenas_screen.py`
- Equipos técnicos: `equipos_tecnicos_service.py` / `equipos_tecnicos_screen.py`

El dashboard administrativo muestra los totales de clientes, producciones, planes de rodaje,
escenas, personal, localizaciones y equipos técnicos. Los totales de recursos se obtienen
del campo `total_items` de la paginación de la API V2.

