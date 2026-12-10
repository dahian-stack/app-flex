"""Estado de la conexion con la API."""

import httpx

from config import BASE_URL

_estado = {"en_linea": True}


def en_linea() -> bool:
    return _estado["en_linea"]


def marcar(valor: bool):
    _estado["en_linea"] = valor


def probar() -> bool:
    """Pregunta a la API si responde. No lanza excepciones."""
    try:
        respuesta = httpx.get(BASE_URL + "/", timeout=6)
        return respuesta.status_code < 500
    except httpx.HTTPError:
        return False
