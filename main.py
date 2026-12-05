import asyncio
import flet as ft
from services import clientes_service
from services.api_client import api, ApiError
from services.sesion_local import SesionLocal
from ui import theme
from ui.components import aviso, boton_tema
from ui.screens.login_screen import build_login
from ui.screens.produccion_form import build_form
from ui.screens.producciones_screen import build_producciones
from ui.screens.dashboard_screen import build_dashboard


async def main(page: ft.Page):
    page.title = "MEDIAPRO"
    page.padding = 20
    theme.aplicar_temas(page)

    sesion_local = SesionLocal()
    sesion = {"usuario": None, "modulos": []}

    def mostrar_login():
        sesion["usuario"] = None
        page.appbar = None
        page.drawer = None
        page.controls.clear()
        page.add(build_login(page, on_login_ok=login_exitoso))
        page.update()

    async def sesion_vencida():
        api.token = None
        await sesion_local.borrar()
        mostrar_login()

    async def cerrar_sesion():
        try:
            await asyncio.to_thread(api.logout)
        except ApiError:
            pass
        await sesion_local.borrar()
        mostrar_login()

    async def mostrar_modulo(indice):
        contenido, cargar = sesion["modulos"][indice][3]()
        page.controls.clear()
        page.add(contenido)
        page.update()
        await cargar()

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
            on_guardado=lambda: mostrar_modulo(0),
            on_cancelar=lambda: mostrar_modulo(0),
            on_sesion_vencida=sesion_vencida,
        ))
        page.update()

    async def login_exitoso(usuario):
        await sesion_local.guardar(api.token)
        await mostrar_app(usuario)

    async def mostrar_app(usuario):
        sesion["usuario"] = usuario
        es_admin = usuario["role"] == "admin"

        # Cada módulo: (nombre, ícono, ícono seleccionado, función que arma la pantalla)
        sesion["modulos"] = [
            ("Producciones" if es_admin else "Mis producciones",
             ft.Icons.MOVIE_OUTLINED, ft.Icons.MOVIE,
             lambda: build_producciones(page, es_admin, sesion_vencida, ir_a_formulario)),
        ]

        if es_admin:
            sesion["modulos"].append(
                ("Dashboard", ft.Icons.DASHBOARD_OUTLINED, ft.Icons.DASHBOARD,
                 lambda: build_dashboard(page, sesion_vencida))
            )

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

        async def abrir_menu(e):
            await page.show_drawer()

        page.drawer = ft.NavigationDrawer(
            selected_index=0,
            on_change=cambiar,
            controls=[
                ft.Container(
                    padding=ft.Padding.all(16),
                    content=ft.Column(
                        controls=[
                            ft.Text(usuario["name"], size=16, weight=ft.FontWeight.BOLD),
                            ft.Text(usuario["role"], size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                        ]
                    ),
                ),
                *destinos,
            ],
        )
        page.appbar = ft.AppBar(
            title=ft.Text("MEDIAPRO"),
            leading=ft.IconButton(icon=ft.Icons.MENU, on_click=abrir_menu),
            actions=[boton_tema(page)],
        )
        await mostrar_modulo(0)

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
        await mostrar_app(datos["user"])
    else:
        mostrar_login()


ft.run(main)