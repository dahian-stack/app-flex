import asyncio
import flet as ft
from services import departamentos_service
from services.api_client import ApiError


def _numero(valor) -> str:
    try:
        return f"{int(valor):,}"
    except (TypeError, ValueError):
        return "—"


def build_departamentos(page: ft.Page, on_sesion_vencida):
    datos = {"lista": []}

    buscar = ft.TextField(label="Buscar departamento", prefix_icon=ft.Icons.SEARCH,
                          on_change=lambda e: mostrar())
    total = ft.Text("", size=12, color=ft.Colors.ON_SURFACE_VARIANT)
    cargando = ft.ProgressRing(visible=False, width=22, height=22)
    mensaje_error = ft.Text(color=ft.Colors.ERROR)
    boton_reintentar = ft.TextButton("Reintentar", on_click=lambda e: cargar())
    fila_error = ft.Row(controls=[mensaje_error, boton_reintentar], visible=False)
    lista = ft.Column(spacing=8)

    def tarjeta(d: dict) -> ft.Container:
        controles = [
            ft.Text(d.get("name") or "—", size=16, weight=ft.FontWeight.W_600),
            ft.Text(
                f"Población: {_numero(d.get('population'))}  ·  "
                f"Superficie: {_numero(d.get('surface'))} km²  ·  "
                f"Prefijo: {d.get('phonePrefix') or '—'}",
                size=12, color=ft.Colors.ON_SURFACE_VARIANT,
            ),
        ]
        if d.get("description"):
            controles.append(ft.Text(d["description"], size=12, max_lines=3,
                                     overflow=ft.TextOverflow.ELLIPSIS))
        return ft.Container(
            padding=14,
            border_radius=5,
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            border=ft.Border.all(1, ft.Colors.OUTLINE),
            content=ft.Column(spacing=4, controls=controles),
        )

    def mostrar():
        texto = buscar.value.strip().lower()
        filtrados = [d for d in datos["lista"] if texto in (d.get("name") or "").lower()]
        filtrados.sort(key=lambda d: d.get("name") or "")
        lista.controls = [tarjeta(d) for d in filtrados] or [ft.Text("No se encontraron departamentos.")]
        total.value = f"{len(filtrados)} departamentos"
        page.update()

    async def cargar():
        cargando.visible = True
        fila_error.visible = False
        page.update()
        try:
            datos["lista"] = await asyncio.to_thread(departamentos_service.listar)
        except ApiError as ex:
            cargando.visible = False
            if ex.status == 401:
                await on_sesion_vencida()
                return
            mensaje_error.value = ex.message
            fila_error.visible = True
            page.update()
            return
        cargando.visible = False
        mostrar()

    contenido = ft.Column(
        controls=[
            ft.Text("Departamentos de Colombia", size=24, weight=ft.FontWeight.W_600),
            ft.Text("Información de la API pública, consultada a través de la API de MEDIAPRO.",
                    size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            buscar,
            ft.Row(controls=[cargando, total]),
            fila_error,
            lista,
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    return contenido, cargar