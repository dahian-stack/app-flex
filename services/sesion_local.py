import json
import flet as ft

_CLAVE = "mediapro.token"
_CLAVE_USUARIO = "mediapro.usuario"


class SesionLocal:
    """Guarda el token y el usuario en el almacenamiento local del dispositivo."""

    def __init__(self):
        self._prefs = ft.SharedPreferences()  # hay que conservar esta referencia

    async def guardar(self, token: str, usuario: dict | None = None):
        await self._prefs.set(_CLAVE, token)
        if usuario is not None:
            await self._prefs.set(_CLAVE_USUARIO, json.dumps(usuario))

    async def leer(self):
        return await self._prefs.get(_CLAVE)

    async def leer_usuario(self):
        crudo = await self._prefs.get(_CLAVE_USUARIO)
        if not crudo:
            return None
        try:
            return json.loads(crudo)
        except ValueError:
            return None

    async def borrar(self):
        await self._prefs.remove(_CLAVE)
        await self._prefs.remove(_CLAVE_USUARIO)