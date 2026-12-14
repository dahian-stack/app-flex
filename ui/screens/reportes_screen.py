import asyncio
import datetime
import flet as ft

from services import reportes_service
from services.api_client import ApiError
from ui.components import aviso, encabezado, panel


def build_reportes(page: ft.Page, on_sesion_vencida):
    desde = ft.TextField(label="Desde (AAAA-MM-DD)", hint_text="2026-01-01", width=220)
    hasta = ft.TextField(label="Hasta (AAAA-MM-DD)", hint_text="2026-12-31", width=220)
    estado = ft.TextField(label="Estado", hint_text="En proceso", width=220)
    tipo = ft.TextField(label="Tipo de producción", hint_text="Cortometraje", width=220)
    progreso = ft.ProgressRing(visible=False, width=22, height=22)
    resultado = ft.Text("Selecciona los filtros y el formato que deseas exportar.", size=12,
                        color=ft.Colors.ON_SURFACE_VARIANT)
    botones = []

    async def exportar(formato: str):
        # Validar fechas antes de enviar la petición.
        for campo, nombre in ((desde, "fecha inicial"), (hasta, "fecha final")):
            valor = (campo.value or "").strip()
            if valor:
                try:
                    datetime.date.fromisoformat(valor)
                except ValueError:
                    aviso(page, f"La {nombre} debe tener formato AAAA-MM-DD.")
                    return
        if desde.value and hasta.value and desde.value > hasta.value:
            aviso(page, "La fecha inicial no puede ser posterior a la fecha final.")
            return

        progreso.visible = True
        resultado.value = f"Generando reporte {formato.upper()}…"
        for boton in botones:
            boton.disabled = True
        page.update()
        try:
            ruta = await asyncio.to_thread(
                reportes_service.descargar,
                formato,
                None,
                (desde.value or "").strip(),
                (hasta.value or "").strip(),
                (estado.value or "").strip(),
                (tipo.value or "").strip(),
            )
        except ApiError as ex:
            progreso.visible = False
            for boton in botones:
                boton.disabled = False
            if ex.status == 401:
                await on_sesion_vencida()
                return
            resultado.value = ex.message
            page.update()
            aviso(page, ex.message)
            return
        except Exception as ex:
            progreso.visible = False
            for boton in botones:
                boton.disabled = False
            resultado.value = f"No se pudo guardar el reporte: {ex}"
            page.update()
            return

        progreso.visible = False
        for boton in botones:
            boton.disabled = False
        resultado.value = f"Reporte {formato.upper()} generado correctamente."
        page.update()
        aviso(page, f"Archivo guardado en: {ruta}")

    boton_excel = ft.Button(
        "Exportar Excel", icon=ft.Icons.TABLE_VIEW,
        on_click=lambda e: exportar("excel"),
    )
    boton_pdf = ft.Button(
        "Exportar PDF", icon=ft.Icons.PICTURE_AS_PDF,
        on_click=lambda e: exportar("pdf"),
    )
    botones.extend([boton_excel, boton_pdf])

    contenido = ft.Column(
        controls=[
            encabezado("Informes", "Reportes de", "producción."),
            ft.Text("Genera archivos descargables con el historial y los indicadores "
                    "de las producciones.", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            panel(ft.Column(spacing=12, controls=[
                ft.Text("Filtros del reporte", weight=ft.FontWeight.W_600),
                ft.Row(wrap=True, spacing=12, run_spacing=8, controls=[desde, hasta]),
                ft.Row(wrap=True, spacing=12, run_spacing=8, controls=[estado, tipo]),
                ft.Text("Deja un filtro vacío para incluir todos los registros.", size=11,
                        color=ft.Colors.ON_SURFACE_VARIANT),
            ])),
            panel(ft.Column(spacing=12, controls=[
                ft.Text("Formato de exportación", weight=ft.FontWeight.W_600),
                ft.Row(wrap=True, controls=botones, spacing=12),
                ft.Row(spacing=10, controls=[progreso, ft.Container(expand=True, content=resultado)]),
            ])),
        ],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    return contenido, lambda: asyncio.sleep(0)
