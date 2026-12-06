import flet as ft
from ui import theme

VIOLETA = "#9862d1"
LILA = "#b88be8"


def boton_tema(page: ft.Page) -> ft.IconButton:
    def icono():
        if page.theme_mode == ft.ThemeMode.DARK:
            return ft.Icons.LIGHT_MODE
        return ft.Icons.DARK_MODE

    boton = ft.IconButton(icon=icono(), icon_color=ft.Colors.PRIMARY, tooltip="Cambiar tema")

    def alternar(e):
        theme.alternar_tema(page)
        boton.icon = icono()
        page.update()

    boton.on_click = alternar
    return boton


def aviso(page: ft.Page, texto: str):
    """Mensaje corto en la parte de abajo de la pantalla."""
    page.show_dialog(ft.SnackBar(content=ft.Text(texto)))


def marca(size: int = 20) -> ft.Text:
    """Logotipo de texto: MEDIA + PRO en violeta."""
    return ft.Text(
        spans=[
            ft.TextSpan("MEDIA"),
            ft.TextSpan("PRO", style=ft.TextStyle(color=ft.Colors.PRIMARY)),
        ],
        size=size,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.ON_SURFACE,
    )


def encabezado(eyebrow: str, texto: str, acento: str) -> ft.Column:
    """Título al estilo de la web: etiqueta pequeña + texto con la palabra final en cursiva."""
    return ft.Column(
        spacing=4,
        controls=[
            ft.Row(spacing=8, controls=[
                ft.Container(width=7, height=7, bgcolor=ft.Colors.PRIMARY, border_radius=4),
                ft.Text(eyebrow.upper(), size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY),
            ]),
            ft.Text(
                spans=[
                    ft.TextSpan(texto + " "),
                    ft.TextSpan(acento, style=ft.TextStyle(italic=True, color=ft.Colors.PRIMARY)),
                ],
                size=30,
                weight=ft.FontWeight.W_600,
                color=ft.Colors.ON_SURFACE,
            ),
        ],
    )


def panel(contenido, padding: int = 16) -> ft.Container:
    """Tarjeta morada con borde, como las de la web."""
    return ft.Container(
        padding=padding,
        border_radius=5,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border=ft.Border.all(1, ft.Colors.OUTLINE),
        content=contenido,
    )


def tabla_estilizada(columns, rows=None) -> ft.DataTable:
    """DataTable con encabezado lila; si alguna opción de estilo no existe, usa la básica."""
    estilo = dict(
        heading_row_color=ft.Colors.with_opacity(0.10, VIOLETA),
        heading_text_style=ft.TextStyle(size=11, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY),
        column_spacing=24,
        divider_thickness=0.5,
    )
    try:
        return ft.DataTable(columns=columns, rows=rows or [], **estilo)
    except TypeError:
        return ft.DataTable(columns=columns, rows=rows or [])


def chip(texto: str) -> ft.Container:
    """Etiqueta de color para estados y tipos."""
    t = (texto or "").lower()
    if any(w in t for w in ("final", "termin", "complet", "entreg")):
        color = ft.Colors.TEAL_400
    elif any(w in t for w in ("activ", "curso")):
        color = ft.Colors.GREEN_400
    elif "planific" in t:
        color = ft.Colors.BLUE_400
    elif any(w in t for w in ("pausa", "suspend", "cancel")):
        color = ft.Colors.AMBER_700
    else:
        color = ft.Colors.PURPLE_400
    return ft.Container(
        padding=ft.Padding(left=10, top=3, right=10, bottom=3),
        border_radius=12,
        bgcolor=ft.Colors.with_opacity(0.18, color),
        content=ft.Text(texto or "—", size=11, weight=ft.FontWeight.W_600, color=color),
    )


def boton_degradado(texto: str, on_click, icono=ft.Icons.ARROW_RIGHT_ALT,
                    expand: bool = False) -> ft.Container:
    return ft.Container(
        expand=expand,
        height=46,
        border_radius=3,
        ink=True,
        padding=ft.Padding(left=24, top=0, right=24, bottom=0),
        alignment=ft.Alignment.CENTER,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.CENTER_LEFT,
            end=ft.Alignment.CENTER_RIGHT,
            colors=[VIOLETA, "#6940a0"],
        ),
        on_click=on_click,
        content=ft.Row(
            tight=True,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Text(texto, size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ft.Icon(icono, color=ft.Colors.WHITE),
            ],
        ),
    )


def emblema() -> ft.Column:
    """Óvalos con 'MP', como en el inicio de la web."""
    linea = ft.Colors.with_opacity(0.35, LILA)
    linea_suave = ft.Colors.with_opacity(0.2, LILA)
    return ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=10,
        controls=[
            ft.Stack(
                width=250,
                height=190,
                controls=[
                    ft.Container(width=250, height=170, left=0, top=10, border_radius=125,
                                 border=ft.Border.all(1, linea)),
                    ft.Container(width=226, height=146, left=12, top=22, border_radius=113,
                                 border=ft.Border.all(1, linea_suave)),
                    ft.Container(width=100, height=100, left=75, top=45, border_radius=50,
                                 border=ft.Border.all(1, linea), alignment=ft.Alignment.CENTER,
                                 content=ft.Text("MP", size=28, color=ft.Colors.ON_SURFACE)),
                    ft.Icon(ft.Icons.AC_UNIT, size=14, color=ft.Colors.PRIMARY, left=118, top=118),
                ],
            ),
            ft.Text("IMAGINAR · CREAR · CONTAR", size=9, color=ft.Colors.ON_SURFACE_VARIANT),
        ],
    )


def hero(linea_nombre: str, on_explorar) -> ft.Container:
    """Tarjeta de bienvenida, como el inicio de la web."""
    texto = ft.Column(
        spacing=6,
        controls=[
            ft.Row(spacing=8, controls=[
                ft.Container(width=7, height=7, bgcolor=ft.Colors.PRIMARY, border_radius=4),
                ft.Text("CENTRO DE CONTROL · MEDIAPRO", size=10,
                        weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY),
            ]),
            ft.Text("Bienvenidx,", size=36, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
            ft.Text(f"{linea_nombre}.", size=36, weight=ft.FontWeight.W_600, color=ft.Colors.ON_SURFACE),
            ft.Text(
                spans=[ft.TextSpan("Todo empieza aquí.",
                                   style=ft.TextStyle(italic=True, color=ft.Colors.PRIMARY))],
                size=36,
            ),
            ft.Text("Administra los recursos, clientes y proyectos de producción "
                    "audiovisual desde un solo espacio.",
                    size=13, color=ft.Colors.ON_SURFACE_VARIANT),
            ft.Row(controls=[boton_degradado("EXPLORAR MÓDULOS", on_explorar, ft.Icons.SOUTH_EAST)]),
            ft.Text("MEDIAPRO / ADMINISTRACIÓN / 2026", size=9, color=ft.Colors.ON_SURFACE_VARIANT),
        ],
    )
    return ft.Container(
        padding=24,
        border_radius=5,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border=ft.Border.all(1, ft.Colors.OUTLINE),
        gradient=ft.RadialGradient(
            center=ft.Alignment(0.6, 0),
            radius=0.9,
            colors=[ft.Colors.with_opacity(0.28, VIOLETA), ft.Colors.TRANSPARENT],
        ),
        content=ft.ResponsiveRow(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(col={"xs": 12, "md": 7}, content=texto),
                ft.Container(col={"xs": 12, "md": 5}, alignment=ft.Alignment.CENTER, content=emblema()),
            ],
        ),
    )


def tarjeta_indicador(titulo: str, valor, icono) -> ft.Container:
    """Tarjeta con un indicador numérico, para el dashboard."""
    return ft.Container(
        col={"xs": 6, "md": 3},
        padding=16,
        border_radius=5,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border=ft.Border.all(1, ft.Colors.OUTLINE),
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Icon(icono, color=ft.Colors.PRIMARY),
                ft.Text(str(valor), size=28, weight=ft.FontWeight.BOLD),
                ft.Text(titulo, size=12, color=ft.Colors.ON_SURFACE_VARIANT),
            ],
        ),
    )