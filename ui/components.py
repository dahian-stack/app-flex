import flet as ft
from ui import theme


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