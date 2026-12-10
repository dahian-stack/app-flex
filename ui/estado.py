"""Indicador de conexión y última sincronización."""

from datetime import datetime

import flet as ft


def crear() -> ft.Container:
    return ft.Container(
        padding=ft.Padding(left=10, top=4, right=10, bottom=4),
        border_radius=12,
        content=ft.Row(spacing=6, controls=[]),
    )


def pintar(control: ft.Container, en_linea: bool, ultima: str | None):
    color = ft.Colors.GREEN_400 if en_linea else ft.Colors.AMBER_700
    control.bgcolor = ft.Colors.with_opacity(0.15, color)
    control.content.controls = [
        ft.Container(width=8, height=8, border_radius=4, bgcolor=color),
        ft.Text("En línea" if en_linea else "Sin conexión",
                size=11, weight=ft.FontWeight.BOLD, color=color),
        ft.Text(_fecha(ultima), size=11, color=ft.Colors.ON_SURFACE_VARIANT),
    ]


def _fecha(valor: str | None) -> str:
    if not valor:
        return "sin sincronizar"
    try:
        momento = datetime.fromisoformat(valor)
    except ValueError:
        return "sincronizado"
    return "· " + momento.astimezone().strftime("%d/%m %H:%M")
