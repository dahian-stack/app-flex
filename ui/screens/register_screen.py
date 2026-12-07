import asyncio
import re
import flet as ft
import validators
from services.api_client import api, ApiError
from ui.screens.login_screen import (
    boton_auth, campo_auth, envolver, eyebrow, mensaje_api, tarjeta_auth, titulo_auth,
)

URL_TERMINOS = "https://imagenescreativas.online/terminos-de-servicio"
URL_PRIVACIDAD = "https://imagenescreativas.online/politica-de-privacidad"
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def build_registro(page: ft.Page, on_registro_ok, on_login):
    page.padding = 0

    nombre = campo_auth(label="Nombre completo", hint_text="Tu nombre y apellido")
    email = campo_auth(label="Correo electrónico", hint_text="nombre@correo.com",
                       keyboard_type=ft.KeyboardType.EMAIL)
    password = campo_auth(label="Contraseña", hint_text="Crea una contraseña",
                          password=True, can_reveal_password=True)
    confirmacion = campo_auth(label="Confirmar contraseña", hint_text="Escribe nuevamente tu contraseña",
                              password=True, can_reveal_password=True)
    acepto = ft.Checkbox(value=False)
    error_terminos = ft.Text(color=ft.Colors.ERROR, size=12)
    error_general = ft.Text(color=ft.Colors.ERROR, size=12)
    cargando = ft.ProgressRing(visible=False, width=22, height=22, color=ft.Colors.PRIMARY)

    # nombre del campo en la API -> control del formulario
    campos_api = {"name": nombre, "email": email, "password": password}

    def validar() -> bool:
        for campo in (nombre, email, password, confirmacion):
            campo.error = None
        error_terminos.value = ""
        error_general.value = ""

        reglas = [
            (nombre, validators.texto(nombre.value, "El nombre", 3, 100, True)),
            (email, None if _EMAIL.match((email.value or "").strip()) else "Escribe un correo válido."),
            (password, None if len(password.value or "") >= 8
             else "La contraseña debe tener al menos 8 caracteres."),
            (confirmacion, None if confirmacion.value == password.value
             else "Las contraseñas no coinciden."),
        ]
        hay_error = False
        for campo, texto in reglas:
            if texto:
                campo.error = texto
                hay_error = True
        if not acepto.value:
            error_terminos.value = "Debes aceptar los Términos de Servicio y la Política de Privacidad."
            hay_error = True
        page.update()
        return not hay_error

    async def registrar(e):
        if not validar():
            return
        cargando.visible = True
        page.update()
        try:
            usuario = await asyncio.to_thread(
                api.register, nombre.value.strip(), email.value.strip().lower(),
                password.value, confirmacion.value, True)
        except ApiError as ex:
            cargando.visible = False
            if ex.status == 422 and ex.errors:
                for clave, mensajes in ex.errors.items():
                    if clave in campos_api:
                        campos_api[clave].error = mensajes[0]
                    elif clave == "accept_terms":
                        error_terminos.value = mensajes[0]
                    else:
                        error_general.value = mensajes[0]
            else:
                error_general.value = mensaje_api(ex)
            page.update()
            return

        await on_registro_ok(usuario)

    estilo_link = ft.TextStyle(color=ft.Colors.PRIMARY, decoration=ft.TextDecoration.UNDERLINE)
    terminos = ft.Container(
        padding=12,
        border_radius=3,
        border=ft.Border.all(1, ft.Colors.OUTLINE),
        content=ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                acepto,
                ft.Text(
                    expand=True,
                    size=12,
                    spans=[
                        ft.TextSpan("Acepto que he leído y acepto nuestros "),
                        ft.TextSpan("Términos de Servicio", url=URL_TERMINOS, style=estilo_link),
                        ft.TextSpan(" y nuestra "),
                        ft.TextSpan("Política de Privacidad", url=URL_PRIVACIDAD, style=estilo_link),
                        ft.TextSpan("."),
                    ],
                ),
            ],
        ),
    )

    tarjeta = tarjeta_auth([
        eyebrow("FORMA PARTE DE MEDIAPRO"),
        titulo_auth("Crea tu", "cuenta."),
        ft.Text("Regístrate para conocer y seguir tus producciones.",
                size=13, color=ft.Colors.ON_SURFACE_VARIANT),
        nombre,
        email,
        password,
        confirmacion,
        terminos,
        error_terminos,
        ft.Row(controls=[boton_auth("CREAR CUENTA", registrar)]),
        ft.Row(controls=[cargando, error_general], spacing=10),
        ft.Divider(height=1, color=ft.Colors.OUTLINE),
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=0,
            controls=[
                ft.Text("¿Ya tienes una cuenta?", size=13, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.TextButton("Inicia sesión", on_click=lambda e: on_login()),
            ],
        ),
    ])
    return envolver(page, tarjeta)