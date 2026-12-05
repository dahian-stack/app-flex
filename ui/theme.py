import flet as ft

VIOLETA = "#a779e8"  # color base de MEDIAPRO


def aplicar_temas(page: ft.Page):
    # Tema claro: blanco con lilas suaves
    page.theme = ft.Theme(
        color_scheme_seed=VIOLETA,
        color_scheme=ft.ColorScheme(
            primary="#6d3fb0",
            on_primary="#ffffff",
            secondary="#9862d1",
            surface="#f6f0fd",
            on_surface="#2a1a40",
            on_surface_variant="#6b5a85",
            outline="#cdb9e8",
            error="#b3264e",
        ),
    )
    # Tema oscuro: el de la web (public/css/mediapro-auth.css)
    page.dark_theme = ft.Theme(
        color_scheme_seed=VIOLETA,
        color_scheme=ft.ColorScheme(
            primary="#9862d1",
            on_primary="#ffffff",
            secondary="#c99cf0",
            surface="#090711",
            on_surface="#f8f4ff",
            on_surface_variant="#b9aec8",
            outline="#4a3d5e",
            error="#f2a9bd",
        ),
    )
    page.theme_mode = ft.ThemeMode.DARK


def alternar_tema(page: ft.Page):
    if page.theme_mode == ft.ThemeMode.DARK:
        page.theme_mode = ft.ThemeMode.LIGHT
    else:
        page.theme_mode = ft.ThemeMode.DARK