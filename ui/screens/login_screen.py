import asyncio
import datetime
import flet as ft
from services.api_client import api, ApiError
from ui.components import boton_tema, marca

VIOLETA = "#9862d1"
LILA = "#b88be8"


def mensaje_api(error: ApiError) -> str:
    if error.status == 422 and error.errors:
        return " ".join(m for lista in error.errors.values() for m in lista)
    if error.status == 429:
        return "Demasiados intentos. Espera un minuto e inténtalo de nuevo."
    return error.message


def campo_auth(**kwargs) -> ft.TextField:
    return ft.TextField(
        filled=True,
        bgcolor=ft.Colors.SURFACE,
        border_color=ft.Colors.OUTLINE,
        focused_border_color=ft.Colors.PRIMARY,
        border_radius=3,
        color=ft.Colors.ON_SURFACE,
        cursor_color=ft.Colors.PRIMARY,
        label_style=ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT, size=13),
        **kwargs,
    )


def marca_auth() -> ft.Column:
    return ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=6,
        controls=[
            ft.Image(src="logo.svg", width=64, height=64),
            marca(34),
            ft.Text("IMÁGENES CREATIVAS · PRODUCCIÓN AUDIOVISUAL", size=9,
                    color=ft.Colors.ON_SURFACE_VARIANT, text_align=ft.TextAlign.CENTER),
        ],
    )


def boton_auth(texto: str, on_click) -> ft.Container:
    return ft.Container(
        expand=True,
        height=48,
        border_radius=3,
        ink=True,
        alignment=ft.Alignment.CENTER,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.CENTER_LEFT,
            end=ft.Alignment.CENTER_RIGHT,
            colors=[VIOLETA, "#6940a0"],
        ),
        on_click=on_click,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=10,
            controls=[
                ft.Text(texto, size=12, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ft.Icon(ft.Icons.ARROW_RIGHT_ALT, color=ft.Colors.WHITE),
            ],
        ),
    )


def pie_auth() -> ft.Row:
    return ft.Row(
        alignment=ft.MainAxisAlignment.CENTER,
        controls=[ft.Text(f"© {datetime.date.today().year} MEDIAPRO · IMÁGENES CREATIVAS",
                          size=9, color=ft.Colors.ON_SURFACE_VARIANT, text_align=ft.TextAlign.CENTER)],
    )


def fondo_auth(contenido) -> ft.Stack:
    """Fondo con resplandor y círculos decorativos, igual que la web."""
    linea = ft.Colors.with_opacity(0.12, LILA)
    return ft.Stack(
        expand=True,
        controls=[
            ft.Container(
                expand=True,
                gradient=ft.RadialGradient(
                    center=ft.Alignment(-0.7, -0.8),
                    radius=1.1,
                    colors=[ft.Colors.with_opacity(0.22, VIOLETA), ft.Colors.TRANSPARENT],
                ),
            ),
            ft.Container(width=520, height=340, right=-200, top=70, border_radius=260,
                         border=ft.Border.all(1, linea)),
            ft.Container(width=300, height=300, left=-130, bottom=-110, border_radius=150,
                         border=ft.Border.all(1, linea)),
            contenido,
        ],
    )


def tarjeta_auth(controles) -> ft.Container:
    return ft.Container(
        col={"xs": 12, "sm": 10, "md": 6, "lg": 4},
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border=ft.Border.all(1, ft.Colors.OUTLINE),
        border_radius=5,
        padding=28,
        shadow=ft.BoxShadow(blur_radius=40, spread_radius=0,
                            color=ft.Colors.with_opacity(0.25, VIOLETA)),
        content=ft.Column(
            controls=controles,
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )


def eyebrow(texto: str) -> ft.Row:
    return ft.Row(
        spacing=8,
        controls=[
            ft.Container(width=7, height=7, bgcolor=ft.Colors.PRIMARY, border_radius=4),
            ft.Text(texto, size=10, weight=ft.FontWeight.BOLD, color=ft.Colors.PRIMARY),
        ],
    )


def titulo_auth(texto: str, acento: str) -> ft.Text:
    return ft.Text(
        spans=[
            ft.TextSpan(texto + " "),
            ft.TextSpan(acento, style=ft.TextStyle(italic=True, color=ft.Colors.PRIMARY)),
        ],
        size=36,
        weight=ft.FontWeight.W_600,
        color=ft.Colors.ON_SURFACE,
    )


def envolver(page: ft.Page, tarjeta: ft.Container) -> ft.Stack:
    contenido = ft.SafeArea(
        expand=True,
        content=ft.Column(
            controls=[
                ft.Row(controls=[boton_tema(page)], alignment=ft.MainAxisAlignment.END),
                marca_auth(),
                ft.ResponsiveRow(controls=[tarjeta], alignment=ft.MainAxisAlignment.CENTER),
                pie_auth(),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            alignment=ft.MainAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=24,
            expand=True,
        ),
    )
    return fondo_auth(contenido)


def build_login(page: ft.Page, on_login_ok, on_registro):
    page.padding = 0  # el fondo ocupa toda la pantalla

    email = campo_auth(label="Correo electrónico", hint_text="nombre@correo.com",
                       keyboard_type=ft.KeyboardType.EMAIL)
    password = campo_auth(label="Contraseña", password=True, can_reveal_password=True)
    error = ft.Text(color=ft.Colors.ERROR, size=12)
    cargando = ft.ProgressRing(visible=False, width=22, height=22, color=ft.Colors.PRIMARY)

    async def entrar(e):
        error.value = ""
        if not email.value or not password.value:
            error.value = "Escribe tu correo y tu contraseña."
            page.update()
            return

        cargando.visible = True
        page.update()
        try:
            usuario = await asyncio.to_thread(api.login, email.value.strip(), password.value)
        except ApiError as ex:
            error.value = mensaje_api(ex)
            cargando.visible = False
            page.update()
            return

        await on_login_ok(usuario)

    password.on_submit = entrar

    tarjeta = tarjeta_auth([
        eyebrow("BIENVENIDO DE NUEVO"),
        titulo_auth("Inicia", "sesión."),
        ft.Text("Accede a tu espacio de trabajo en MEDIAPRO.",
                size=13, color=ft.Colors.ON_SURFACE_VARIANT),
        email,
        password,
        ft.Row(controls=[boton_auth("INICIAR SESIÓN", entrar)]),
        ft.Row(controls=[cargando, error], spacing=10),
        ft.Divider(height=1, color=ft.Colors.OUTLINE),
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=0,
            controls=[
                ft.Text("¿Aún no tienes cuenta?", size=13, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.TextButton("Regístrate aquí", on_click=lambda e: on_registro()),
            ],
        ),
    ])
    return envolver(page, tarjeta)