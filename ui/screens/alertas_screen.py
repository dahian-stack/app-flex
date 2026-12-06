import asyncio
import datetime
import flet as ft
from services import producciones_service
from services.api_client import ApiError
from ui.components import encabezado

PALABRAS_FINAL = ("final", "termin", "complet", "entreg")


def _calcular_alertas(producciones):
    """REGLA DE NEGOCIO: aquí se define cuándo una producción genera una alerta."""
    hoy = datetime.date.today().isoformat()
    alertas = []
    for p in producciones:
        if p.presupuesto_inicial > 0:
            uso = p.presupuesto_gastado / p.presupuesto_inicial
            if uso > 1:
                alertas.append((3, p, "Presupuesto excedido",
                                f"Se ha gastado el {uso:.0%} del presupuesto inicial."))
            elif uso >= 0.9:
                alertas.append((2, p, "Presupuesto en riesgo",
                                f"Se ha gastado el {uso:.0%} del presupuesto inicial."))
        terminada = any(w in p.estado.lower() for w in PALABRAS_FINAL)
        if p.fecha_fin and p.fecha_fin < hoy and not terminada:
            alertas.append((2, p, "Producción retrasada",
                            f"Debía terminar el {p.fecha_fin} y su estado es «{p.estado or 'sin estado'}»."))
    alertas.sort(key=lambda a: -a[0])
    return alertas


def _tarjeta(nivel, p, titulo, detalle):
    color = ft.Colors.ERROR if nivel >= 3 else ft.Colors.AMBER
    etiqueta = "CRÍTICA" if nivel >= 3 else "ATENCIÓN"
    return ft.Container(
        padding=16,
        border_radius=5,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border=ft.Border.all(1, color),
        content=ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=color),
                ft.Column(spacing=3, expand=True, controls=[
                    ft.Row(wrap=True, spacing=10, controls=[
                        ft.Text(titulo, weight=ft.FontWeight.BOLD, color=color),
                        ft.Container(
                            padding=ft.Padding(left=8, top=2, right=8, bottom=2),
                            border_radius=10,
                            bgcolor=ft.Colors.with_opacity(0.18, color),
                            content=ft.Text(etiqueta, size=9, weight=ft.FontWeight.BOLD, color=color),
                        ),
                    ]),
                    ft.Text(p.titulo, size=16, weight=ft.FontWeight.W_600),
                    ft.Text(f"Cliente: {p.cliente}", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                    ft.Text(detalle, size=12),
                ]),
            ],
        ),
    )


def build_alertas(page: ft.Page, on_sesion_vencida):
    cargando = ft.ProgressRing(visible=False, width=22, height=22)
    mensaje_error = ft.Text(color=ft.Colors.ERROR)
    boton_reintentar = ft.TextButton("Reintentar", on_click=lambda e: cargar())
    fila_error = ft.Row(controls=[mensaje_error, boton_reintentar], visible=False)
    resumen = ft.Container(visible=False, padding=16, border_radius=5)
    lista = ft.Column(spacing=10)

    async def cargar():
        cargando.visible = True
        fila_error.visible = False
        page.update()
        try:
            producciones = await asyncio.to_thread(producciones_service.todas)
        except ApiError as ex:
            cargando.visible = False
            if ex.status == 401:
                await on_sesion_vencida()
                return
            mensaje_error.value = ex.message
            fila_error.visible = True
            page.update()
            return

        alertas = _calcular_alertas(producciones)
        criticas = len([a for a in alertas if a[0] >= 3])
        if alertas:
            color = ft.Colors.ERROR if criticas else ft.Colors.AMBER
            resumen.bgcolor = ft.Colors.with_opacity(0.15, color)
            resumen.border = ft.Border.all(1, color)
            resumen.content = ft.Row(controls=[
                ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED, color=color),
                ft.Text(f"{len(alertas)} alertas activas ({criticas} críticas)",
                        weight=ft.FontWeight.BOLD),
            ])
        else:
            resumen.bgcolor = ft.Colors.with_opacity(0.15, ft.Colors.GREEN)
            resumen.border = ft.Border.all(1, ft.Colors.GREEN)
            resumen.content = ft.Row(controls=[
                ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, color=ft.Colors.GREEN),
                ft.Text("No hay alertas activas.", weight=ft.FontWeight.BOLD),
            ])
        resumen.visible = True
        lista.controls = [_tarjeta(n, p, t, d) for n, p, t, d in alertas]
        cargando.visible = False
        page.update()

    contenido = ft.Column(
        controls=[
            encabezado("Seguimiento", "Centro de", "alertas."),
            ft.Text("Producciones que requieren atención: presupuesto cerca del límite "
                    "o fecha de fin vencida.", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Row(controls=[cargando]),
            fila_error,
            resumen,
            lista,
        ],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    return contenido, cargar