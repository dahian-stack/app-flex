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