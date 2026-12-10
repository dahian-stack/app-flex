import asyncio

import flet as ft

from services import clientes_service, db_local, reportes_service
from services.api_client import ApiError
from ui.components import aviso, boton_degradado, encabezado, panel


def build_reportes(page: ft.Page, on_sesion_vencida):
    desde = ft.TextField(label="Desde (AAAA-MM-DD)", dense=True, width=190)
    hasta = ft.TextField(label="Hasta (AAAA-MM-DD)", dense=True, width=190)
    estado = ft.Dropdown(
        label="Estado", width=190, value="",
        options=[ft.dropdown.Option(key="", text="Todos")],
    )
    cliente = ft.Dropdown(
        label="Cliente", width=220, value="",
        options=[ft.dropdown.Option(key="", text="Todos")],
    )
    progreso = ft.ProgressRing(visible=False, width=18, height=18)
    resultado = ft.Text("", size=12, color=ft.Colors.ON_SURFACE_VARIANT, selectable=True)

    def filtros() -> dict:
        return {
            "desde": (desde.value or "").strip(),
            "hasta": (hasta.value or "").strip(),
            "estado": estado.value or "",
            "cliente_id": cliente.value or "",
        }

    async def descargar(formato: str):
        progreso.visible = True
        resultado.value = "Generando el reporte..."
        page.update()
        try:
            nombre, ruta = await asyncio.to_thread(
                reportes_service.descargar, formato, filtros()
            )
            resultado.value = "Listo: " + nombre + " · guardado en " + ruta
        except ApiError as error:
            if error.status == 401:
                await on_sesion_vencida()
                return
            aviso(page, error.message)
            resultado.value = ""
        finally:
            progreso.visible = False
            page.update()

    contenido = ft.Column(
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            encabezado("Reportes", "Exporta tus", "producciones"),
            panel(
                ft.Column(
                    spacing=14,
                    controls=[
                        ft.Text("Filtros del reporte", size=13, weight=ft.FontWeight.BOLD),
                        ft.Row(wrap=True, spacing=12,
                               controls=[desde, hasta, estado, cliente]),
                        ft.Row(
                            spacing=12,
                            controls=[
                                boton_degradado(
                                    "DESCARGAR EXCEL",
                                    lambda e: page.run_task(descargar, "excel"),
                                    ft.Icons.TABLE_VIEW,
                                ),
                                boton_degradado(
                                    "DESCARGAR PDF",
                                    lambda e: page.run_task(descargar, "pdf"),
                                    ft.Icons.PICTURE_AS_PDF,
                                ),
                                progreso,
                            ],
                        ),
                        resultado,
                        ft.Text(
                            "El archivo se genera en el servidor con los filtros elegidos "
                            "y se guarda en la carpeta de la app. Necesitas conexión.",
                            size=11,
                            color=ft.Colors.ON_SURFACE_VARIANT,
                        ),
                    ],
                )
            ),
        ],
    )

    async def cargar():
        try:
            clientes = await asyncio.to_thread(clientes_service.todos)
        except ApiError as error:
            if error.status == 401:
                await on_sesion_vencida()
                return
            clientes = []

        cliente.options = [ft.dropdown.Option(key="", text="Todos")] + [
            ft.dropdown.Option(key=str(c.id), text=c.nombre) for c in clientes
        ]
        estado.options = [ft.dropdown.Option(key="", text="Todos")] + [
            ft.dropdown.Option(key=valor, text=valor) for valor in _estados_locales()
        ]
        page.update()

    return contenido, cargar


def _estados_locales():
    guardadas = db_local.leer_cache("producciones") or []
    estados = {d.get("estado") for d in guardadas if d.get("estado")}
    return sorted(estados)
