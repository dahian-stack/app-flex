"""Pantalla CRUD del módulo equipos-tecnicos."""
from services import equipos_tecnicos_service
from ui.screens.recurso_screen_base import build_recurso


def build_equipos_tecnicos(page, on_sesion_vencida):
    return build_recurso(page, "equipos-tecnicos", equipos_tecnicos_service, on_sesion_vencida)
