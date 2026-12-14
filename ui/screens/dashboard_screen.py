import asyncio
from collections import defaultdict

import flet as ft
import flet_charts as fch

from services import dashboard_service
from services.api_client import ApiError
from ui.components import tarjeta_indicador

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
COLORES = [ft.Colors.PURPLE_300, ft.Colors.PINK_300, ft.Colors.AMBER_400,
           ft.Colors.TEAL_300, ft.Colors.BLUE_300, ft.Colors.ORANGE_300]


def _etiqueta(clave: str) -> str:
    """'2026-03' -> 'Mar 26'"""
    anio, mes = clave.split("-")
    return f"{MESES[int(mes) - 1]} {anio[2:]}"


def _eje_meses(claves):
    return fch.ChartAxis(
        label_size=32,
        labels=[fch.ChartAxisLabel(value=i, label=ft.Text(_etiqueta(c), size=10))
                for i, c in enumerate(claves)],
    )


def _titulo(texto: str) -> ft.Text:
    return ft.Text(texto, size=16, weight=ft.FontWeight.W_600)


def _grafico_estados(producciones):
    conteo = defaultdict(int)
    for p in producciones:
        conteo[p.estado or "Sin estado"] += 1

    secciones, leyenda = [], []
    for i, (nombre, cantidad) in enumerate(conteo.items()):
        color = COLORES[i % len(COLORES)]
        secciones.append(fch.PieChartSection(
            value=cantidad, title=str(cantidad), color=color, radius=90,
            title_style=ft.TextStyle(size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
        ))
        leyenda.append(ft.Row(spacing=6, controls=[
            ft.Container(width=12, height=12, bgcolor=color, border_radius=6),
            ft.Text(nombre, size=12),
        ]))

    return ft.Column(spacing=8, controls=[
        _titulo("Producciones por estado"),
        fch.PieChart(sections=secciones, sections_space=2, center_space_radius=30, height=260),
        ft.Row(controls=leyenda, wrap=True, spacing=16),
    ])


def _graficos_por_mes(producciones):
    inicial, gastado = defaultdict(float), defaultdict(float)
    for p in producciones:
        if len(p.fecha_inicio) >= 7:
            clave = p.fecha_inicio[:7]
            inicial[clave] += p.presupuesto_inicial
            gastado[clave] += p.presupuesto_gastado
    claves = sorted(inicial)[-6:]

    if not claves:
        return [ft.Text("Aún no hay producciones con fecha de inicio para graficar.")]

    barras = fch.BarChart(
        height=280,
        groups=[
            fch.BarChartGroup(x=i, rods=[
                fch.BarChartRod(from_y=0, to_y=inicial[c], width=14, color=ft.Colors.PURPLE_300),
                fch.BarChartRod(from_y=0, to_y=gastado[c], width=14, color=ft.Colors.PINK_300),
            ])
            for i, c in enumerate(claves)
        ],
        bottom_axis=_eje_meses(claves),
        left_axis=fch.ChartAxis(show_labels=False),
    )
    leyenda_barras = ft.Row(spacing=16, controls=[
        ft.Row(spacing=6, controls=[ft.Container(width=12, height=12, bgcolor=ft.Colors.PURPLE_300, border_radius=6), ft.Text("Presupuesto inicial", size=12)]),
        ft.Row(spacing=6, controls=[ft.Container(width=12, height=12, bgcolor=ft.Colors.PINK_300, border_radius=6), ft.Text("Gastado", size=12)]),
    ])

    linea = fch.LineChart(
        height=260,
        min_x=0,
        max_x=max(len(claves) - 1, 1),
        min_y=0,
        data_series=[fch.LineChartData(
            points=[fch.LineChartDataPoint(i, gastado[c]) for i, c in enumerate(claves)],
            color=ft.Colors.PINK_300, stroke_width=4, curved=True,
        )],
        bottom_axis=_eje_meses(claves),
        left_axis=fch.ChartAxis(show_labels=False),
    )

    return [
        ft.Column(spacing=8, controls=[_titulo("Presupuesto por mes (inicio de la producción)"), barras, leyenda_barras]),
        ft.Column(spacing=8, controls=[_titulo("Tendencia del gasto por mes"), linea]),
    ]


def build_dashboard(page: ft.Page, on_sesion_vencida):
    cargando = ft.ProgressRing(visible=False, width=22, height=22)
    mensaje_error = ft.Text(color=ft.Colors.ERROR)
    boton_reintentar = ft.TextButton("Reintentar", on_click=lambda e: cargar())
    fila_error = ft.Row(controls=[mensaje_error, boton_reintentar], visible=False)
    indicadores = ft.ResponsiveRow(controls=[])
    graficos = ft.Column(spacing=24, controls=[])

    async def cargar():
        cargando.visible = True
        fila_error.visible = False
        page.update()
        try:
            resumen, producciones = await asyncio.to_thread(dashboard_service.cargar)
        except ApiError as ex:
            cargando.visible = False
            if ex.status == 401:
                await on_sesion_vencida()
                return
            mensaje_error.value = ex.message
            fila_error.visible = True
            page.update()
            return

        indicadores.controls = [
            tarjeta_indicador("Clientes", resumen.get("total_clientes", 0), ft.Icons.PEOPLE_OUTLINE),
            tarjeta_indicador("Producciones", resumen.get("total_producciones", 0), ft.Icons.MOVIE_OUTLINED),
            tarjeta_indicador("Planes de rodaje", resumen.get("total_planes_rodaje", 0), ft.Icons.EVENT_NOTE_OUTLINED),
            tarjeta_indicador("Escenas", resumen.get("total_escenas", 0), ft.Icons.VIDEOCAM_OUTLINED),
            tarjeta_indicador("Personal", resumen.get("total_personal", 0), ft.Icons.PEOPLE_OUTLINE),
            tarjeta_indicador("Localizaciones", resumen.get("total_localizaciones", 0), ft.Icons.MAP_OUTLINED),
            tarjeta_indicador("Equipos técnicos", resumen.get("total_equipos_tecnicos", 0), ft.Icons.SETTINGS_OUTLINED),
        ]
        graficos.controls = [_grafico_estados(producciones), *_graficos_por_mes(producciones)]
        cargando.visible = False
        page.update()

    contenido = ft.Column(
        controls=[
            ft.Text("Dashboard", size=24, weight=ft.FontWeight.W_600),
            ft.Row(controls=[cargando]),
            fila_error,
            indicadores,
            graficos,
        ],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    return contenido, cargar