import asyncio
import datetime
import time
import flet as ft
from services import clientes_service
from services.api_client import api, ApiError
from services.sesion_local import SesionLocal
from ui import theme
from ui.components import aviso, boton_tema, hero, marca
from ui.screens.alertas_screen import build_alertas
from ui.screens.clientes_screen import build_clientes
from ui.screens.dashboard_screen import build_dashboard
from ui.screens.departamentos_screen import build_departamentos
from ui.screens.login_screen import build_login
from ui.screens.planes_screen import build_planes
from ui.screens.produccion_form import build_form
from ui.screens.producciones_screen import build_producciones
from ui.screens.register_screen import build_registro
from ui.screens.reportes_screen import build_reportes
from ui.screens.localizaciones_screen import build_localizaciones
from ui.screens.personal_screen import build_personal
from ui.screens.escenas_screen import build_escenas
from ui.screens.equipos_tecnicos_screen import build_equipos_tecnicos

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _fecha_corta(iso) -> str:
    if not iso:
        return ""
    try:
        f = datetime.datetime.fromisoformat(iso)
    except ValueError:
        return ""
    return f"{f.day} {MESES[f.month - 1]} {f:%H:%M}"


async def main(page: ft.Page):
    page.title = "MEDIAPRO"
    page.padding = 20
    theme.aplicar_temas(page)

    sesion_local = SesionLocal()
    sesion = {
        "usuario": None, "modulos": [], "indice_producciones": 0,
        "actual": 0, "pantalla": "modulo", "vigilante": None,
    }

    # ---------- Indicador de estado (en línea / sin conexión) ----------
    punto = ft.Container(width=8, height=8, border_radius=4, bgcolor=ft.Colors.GREEN)
    etiqueta = ft.Text("", size=10, color=ft.Colors.ON_SURFACE_VARIANT)

    def pintar_estado():
        cuando = _fecha_corta(api.ultima_sync)
        if api.sin_conexion:
            punto.bgcolor = ft.Colors.AMBER
            etiqueta.value = "Sin conexión" + (f" · datos del {cuando}" if cuando else "")
        else:
            punto.bgcolor = ft.Colors.GREEN
            etiqueta.value = "En línea" + (f" · sincronizado {cuando}" if cuando else "")

    async def recargar_actual():
        if sesion["pantalla"] == "modulo" and sesion["usuario"] is not None:
            await mostrar_modulo(sesion["actual"])

    async def vigilar():
        """Repinta el indicador y, sin conexión, comprueba cada 8 s si volvió."""
        visto = -1
        ultimo_ping = 0.0
        while True:
            await asyncio.sleep(1)
            try:
                if sesion["usuario"] is None:
                    continue
                if api.version_estado != visto:
                    visto = api.version_estado
                    pintar_estado()
                    page.update()
                if api.sin_conexion and time.monotonic() - ultimo_ping >= 8:
                    ultimo_ping = time.monotonic()
                    if await asyncio.to_thread(api.ping):
                        aviso(page, "Conexión recuperada. Sincronizando datos…")
                        await recargar_actual()
            except Exception:
                pass  # el vigilante nunca debe detenerse

    # ---------- Navegación ----------
    def mostrar_login():
        sesion["usuario"] = None
        page.appbar = None
        page.drawer = None
        page.controls.clear()
        page.add(build_login(page, on_login_ok=login_exitoso, on_registro=mostrar_registro))
        page.update()

    def mostrar_registro():
        page.controls.clear()
        page.add(build_registro(page, on_registro_ok=login_exitoso, on_login=mostrar_login))
        page.update()

    async def sesion_vencida():
        # Se conserva el usuario_id hasta borrar exclusivamente su caché SQLite.
        api.token = None
        await asyncio.to_thread(api.borrar_datos_locales)
        await sesion_local.borrar()
        mostrar_login()

    async def cerrar_sesion():
        try:
            await asyncio.to_thread(api.logout)  # revoca el token en el servidor
        except ApiError:
            pass
        await asyncio.to_thread(api.borrar_datos_locales)  # borra la copia local
        await sesion_local.borrar()
        mostrar_login()

    async def mostrar_modulo(indice):
        sesion["actual"] = indice
        sesion["pantalla"] = "modulo"
        contenido, cargar = sesion["modulos"][indice][3]()
        page.controls.clear()
        page.add(contenido)
        page.update()
        await cargar()

    async def volver_a_producciones():
        await mostrar_modulo(sesion["indice_producciones"])

    async def ir_a_formulario(produccion=None):
        try:
            clientes = await asyncio.to_thread(clientes_service.todos)
        except ApiError as ex:
            if ex.status == 401:
                await sesion_vencida()
                return
            aviso(page, ex.message)
            return
        sesion["pantalla"] = "formulario"
        page.controls.clear()
        page.add(build_form(
            page, produccion, clientes,
            on_guardado=volver_a_producciones,
            on_cancelar=volver_a_producciones,
            on_sesion_vencida=sesion_vencida,
        ))
        page.update()

    async def abrir_menu(e):
        await page.show_drawer()

    async def login_exitoso(usuario):
        await sesion_local.guardar(api.token, usuario)
        await mostrar_app(usuario)

    async def mostrar_app(usuario):
        page.padding = 20
        sesion["usuario"] = usuario
        es_admin = usuario["role"] == "admin"

        def dashboard():
            contenido, cargar = build_dashboard(page, sesion_vencida)
            contenido.controls.insert(0, hero("Administrador", abrir_menu))
            return contenido, cargar

        modulo_producciones = (
            "Producciones" if es_admin else "Mis producciones",
            ft.Icons.MOVIE_OUTLINED, ft.Icons.MOVIE,
            lambda: build_producciones(page, es_admin, sesion_vencida, ir_a_formulario),
        )
        modulo_departamentos = (
            "Departamentos", ft.Icons.MAP_OUTLINED, ft.Icons.MAP,
            lambda: build_departamentos(page, sesion_vencida),
        )

        # Cada módulo: (nombre, ícono, ícono seleccionado, función que arma la pantalla)
        if es_admin:
            sesion["modulos"] = [
                ("Dashboard", ft.Icons.DASHBOARD_OUTLINED, ft.Icons.DASHBOARD, dashboard),
                modulo_producciones,
                ("Planes de rodaje", ft.Icons.CALENDAR_MONTH_OUTLINED, ft.Icons.CALENDAR_MONTH,
                 lambda: build_planes(page, sesion_vencida)),
                ("Clientes", ft.Icons.PEOPLE_OUTLINE, ft.Icons.PEOPLE,
                 lambda: build_clientes(page, sesion_vencida)),
                ("Localizaciones", ft.Icons.MAP_OUTLINED, ft.Icons.MAP,
                 lambda: build_localizaciones(page, sesion_vencida)),
                ("Personal", ft.Icons.PEOPLE_OUTLINE, ft.Icons.PEOPLE,
                 lambda: build_personal(page, sesion_vencida)),
                ("Escenas", ft.Icons.MOVIE_OUTLINED, ft.Icons.MOVIE,
                 lambda: build_escenas(page, sesion_vencida)),
                ("Equipos técnicos", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS,
                 lambda: build_equipos_tecnicos(page, sesion_vencida)),
                ("Alertas", ft.Icons.NOTIFICATIONS_OUTLINED, ft.Icons.NOTIFICATIONS,
                 lambda: build_alertas(page, sesion_vencida)),
                ("Reportes", ft.Icons.ASSESSMENT_OUTLINED, ft.Icons.ASSESSMENT,
                 lambda: build_reportes(page, sesion_vencida)),
                modulo_departamentos,
            ]
            sesion["indice_producciones"] = 1
        else:
            sesion["modulos"] = [modulo_producciones, modulo_departamentos]
            sesion["indice_producciones"] = 0

        destinos = [
            ft.NavigationDrawerDestination(label=nombre, icon=icono, selected_icon=icono_sel)
            for nombre, icono, icono_sel, _ in sesion["modulos"]
        ]
        destinos.append(ft.NavigationDrawerDestination(label="Cerrar sesión", icon=ft.Icons.LOGOUT))

        async def cambiar(e):
            indice = e.control.selected_index
            await page.close_drawer()
            if indice == len(sesion["modulos"]):
                await cerrar_sesion()
            else:
                await mostrar_modulo(indice)

        page.drawer = ft.NavigationDrawer(
            selected_index=0,
            on_change=cambiar,
            controls=[
                ft.Container(
                    padding=ft.Padding.all(16),
                    content=ft.Column(
                        controls=[
                            marca(22),
                            ft.Text(usuario["name"], size=16, weight=ft.FontWeight.BOLD),
                            ft.Text(usuario["role"], size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                        ]
                    ),
                ),
                *destinos,
            ],
        )
        pintar_estado()
        page.appbar = ft.AppBar(
            toolbar_height=64,
            title=ft.Column(
                spacing=0,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[marca(18), ft.Row(spacing=6, controls=[punto, etiqueta])],
            ),
            bgcolor=ft.Colors.SURFACE,
            leading=ft.IconButton(icon=ft.Icons.MENU, on_click=abrir_menu),
            actions=[boton_tema(page)],
        )
        await mostrar_modulo(0)

    # --- Arranque: ¿hay una sesión guardada? ---
    page.add(ft.Row(controls=[ft.ProgressRing()], alignment=ft.MainAxisAlignment.CENTER))
    sesion["vigilante"] = asyncio.create_task(vigilar())

    token = await sesion_local.leer()
    if not token:
        mostrar_login()
        return

    usuario_guardado = await sesion_local.leer_usuario()
    api.token = token
    if usuario_guardado:
        api.usuario_id = usuario_guardado.get("id")

    try:
        datos = await asyncio.to_thread(api.request, "GET", "/me")
        usuario = datos["user"]
    except ApiError as ex:
        if ex.status == 0 and usuario_guardado:
            # Sin conexión: se entra con el usuario guardado en el dispositivo.
            usuario = usuario_guardado
        else:
            api.token = None
            if ex.status == 401:
                await sesion_local.borrar()
            mostrar_login()
            if ex.status != 401:
                aviso(page, "No se pudo restaurar la sesión: " + ex.message)
            return

    api.usuario_id = usuario["id"]
    await sesion_local.guardar(token, usuario)
    await mostrar_app(usuario)


ft.run(main, assets_dir="assets")