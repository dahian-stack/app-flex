import flet as ft

_CLAVE = "mediapro.token"


class SesionLocal:
    """Guarda el token en el almacenamiento local del dispositivo."""

    def __init__(self):
        self._prefs = ft.SharedPreferences()  # hay que conservar esta referencia

    async def guardar(self, token: str):
        await self._prefs.set(_CLAVE, token)

    async def leer(self):
        return await self._prefs.get(_CLAVE)

    async def borrar(self):
        await self._prefs.remove(_CLAVE)