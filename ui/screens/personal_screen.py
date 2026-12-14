"""Pantalla CRUD del módulo personal."""
from services import personal_service
from ui.screens.recurso_screen_base import build_recurso


def build_personal(page, on_sesion_vencida):
    return build_recurso(page, "personal", personal_service, on_sesion_vencida)
