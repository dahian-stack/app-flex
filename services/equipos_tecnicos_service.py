"""Acceso CRUD al módulo equipos-tecnicos de la API MEDIAPRO V2."""
from services import _recursos_base

RECURSO = "equipos-tecnicos"


def listar(pagina: int = 1, buscar: str = ""):
    return _recursos_base.listar(RECURSO, pagina, buscar)


def crear(datos: dict):
    return _recursos_base.crear(RECURSO, datos)


def actualizar(identificador: int, datos: dict):
    return _recursos_base.actualizar(RECURSO, identificador, datos)


def eliminar(identificador: int):
    return _recursos_base.eliminar(RECURSO, identificador)
