import asyncio

import flet as ft

from services import clientes_service, conexion, db_local, sync_service, telemetria
from services.api_client import ApiError, api
from services.sesion_local import SesionLocal
from ui import estado as ui_estado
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


async def main(page: ft.Page):
    page.title = "MEDIAPRO"
    page.padding = 20
    theme.aplicar_temas(page)

    telemetria.iniciar_sentry()
    db_local.inicializar()

    sesion_local = SesionLocal()
    sesion = {"usuario": None, "modulos": [], "indice_producciones": 0}
    indicador = ui_estado.crear()

    def pintar_estado():
        ui_estado.pintar(indicador, conexion.en_linea(),
                         db_local.ultima_sincronizacion())

    pintar_estado()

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
        api.token = None
        await sesion_local.borrar()
        db_local.borrar_todo()
        pintar_estado()
        mostrar_login()

    async def cerrar_sesion():
        try:
            await asyncio.to_thread(api.logout)
        except ApiError:
            pass
        await sesion_local.borrar()
        db_local.borrar_todo()
        pintar_estado()
        mostrar_login()

    async def sincronizar():
        try:
            await asyncio.to_thread(sync_service.sincronizar)
            conexion.marcar(True)
        except ApiError as error:
            if error.status == 0:
                conexion.marcar(False)
            elif error.status == 401:
                await sesion_vencida()
                return
        pintar_estado()
        page.update()

    async def vigilar_conexion():
        while True:
            await asyncio.sleep(20)
            disponible = await asyncio.to_thread(conexion.probar)
            if disponible == conexion.en_linea():
                continue
            conexion.marcar(disponible)
            if disponible and sesion["usuario"]:
                await sincronizar()
            pintar_estado()
            page.update()

    async def mostrar_modulo(indice):
        contenido, cargar = sesion["modulos"][indice][3]()
        page.controls.clear()
        page.add(contenido)
        page.update()
        await cargar()
        pintar_estado()
        page.update()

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
        await sesion_local.guardar(api.token)
        await sincronizar()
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
                ("Alertas", ft.Icons.NOTIFICATIONS_OUTLINED, ft.Icons.NOTIFICATIONS,
                 lambda: build_alertas(page, sesion_vencida)),
                ("Reportes", ft.Icons.DESCRIPTION_OUTLINED, ft.Icons.DESCRIPTION,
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
        page.appbar = ft.AppBar(
            title=marca(20),
            bgcolor=ft.Colors.SURFACE,
            leading=ft.IconButton(icon=ft.Icons.MENU, on_click=abrir_menu),
            actions=[indicador, boton_tema(page)],
        )
        await mostrar_modulo(0)

    page.run_task(vigilar_conexion)

    # --- Arranque: ¿hay una sesión guardada? ---
    page.add(ft.Row(controls=[ft.ProgressRing()], alignment=ft.MainAxisAlignment.CENTER))
    token = await sesion_local.leer()
    if token:
        api.token = token
        try:
            datos = await asyncio.to_thread(api.request, "GET", "/me")
        except ApiError as ex:
            api.token = None
            if ex.status == 401:
                await sesion_local.borrar()
            mostrar_login()
            if ex.status != 401:
                aviso(page, "No se pudo restaurar la sesión: " + ex.message)
            return
        await sincronizar()
        await mostrar_app(datos["user"])
    else:
        mostrar_login()


ft.run(main, assets_dir="assets")
