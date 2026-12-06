import flet as ft

VIOLETA = "#a779e8"  # color base de MEDIAPRO


def _esquema(**base):
    """Fija también el color de las tarjetas; si esta versión de Flet no lo admite, usa el básico."""
    try:
        return ft.ColorScheme(**base)
    except TypeError:
        base.pop("surface_container_highest", None)
        return ft.ColorScheme(**base)


def aplicar_temas(page: ft.Page):
    # Tema claro: blanco con lavanda suave
    page.theme = ft.Theme(
        color_scheme_seed=VIOLETA,
        color_scheme=_esquema(
            primary="#7c4dc8",
            on_primary="#ffffff",
            secondary="#9b6fd9",
            surface="#fbf9ff",
            on_surface="#2b1d44",
            on_surface_variant="#6e5f89",
            outline="#d6c6ee",
            surface_container_highest="#f0e8fc",
            error="#b3264e",
        ),
    )
    # Tema oscuro: el de la web (public/css/mediapro-auth.css)
    page.dark_theme = ft.Theme(
        color_scheme_seed=VIOLETA,
        color_scheme=_esquema(
            primary="#9862d1",
            on_primary="#ffffff",
            secondary="#c99cf0",
            surface="#090711",
            on_surface="#f8f4ff",
            on_surface_variant="#b9aec8",
            outline="#3b2f52",
            surface_container_highest="#1b1528",
            error="#f2a9bd",
        ),
    )
    page.theme_mode = ft.ThemeMode.DARK


def alternar_tema(page: ft.Page):
    if page.theme_mode == ft.ThemeMode.DARK:
        page.theme_mode = ft.ThemeMode.LIGHT
    else:
        page.theme_mode = ft.ThemeMode.DARK