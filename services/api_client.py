import datetime
from urllib.parse import urlencode

import httpx
from config import BASE_URL, DEVICE_NAME, TIMEOUT


class ApiError(Exception):
    """status: 401, 403, 422... o 0 si no hay conexión."""

    def __init__(self, status, message, errors=None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.errors = errors or {}


def _clave_cache(path, params) -> str:
    consulta = urlencode(sorted((str(k), str(v)) for k, v in (params or {}).items()))
    return f"{path}?{consulta}"


class ApiClient:
    def __init__(self):
        self.token = None
        self.usuario_id = None
        self.sin_conexion = False
        self.ultima_sync = None      # fecha (ISO) de los datos que se muestran
        self.version_estado = 0      # sube cada vez que cambia el estado, para repintar el indicador
        self._cache = None
        self._cache_fallo = False

    # ---------- Copia local (SQLite) ----------
    def _almacen(self):
        if self._cache is None and not self._cache_fallo:
            try:
                from services.cache_local import CacheLocal
                self._cache = CacheLocal()
            except Exception:
                self._cache_fallo = True  # sin SQLite la app sigue funcionando, solo en línea
        return self._cache

    def _leer_cache(self, path, params):
        almacen = self._almacen()
        if almacen is None or self.usuario_id is None:
            return None
        try:
            return almacen.leer(self.usuario_id, _clave_cache(path, params))
        except Exception:
            return None

    def _guardar_cache(self, path, params, datos, ahora):
        almacen = self._almacen()
        if almacen is None or self.usuario_id is None:
            return
        try:
            almacen.guardar(self.usuario_id, _clave_cache(path, params), datos, ahora)
        except Exception:
            pass

    def borrar_datos_locales(self):
        """Se usa al cerrar sesión: borra la copia local del usuario."""
        almacen = self._almacen()
        usuario_id = self.usuario_id
        if almacen is not None and usuario_id is not None:
            try:
                almacen.borrar_usuario(usuario_id)
            except Exception:
                pass
        self.usuario_id = None
        self.ultima_sync = None
        self.version_estado += 1

    # ---------- Estado de la conexión ----------
    def _cambiar_estado(self, sin_conexion: bool, ultima_sync: str | None = None):
        nueva = ultima_sync or self.ultima_sync
        if sin_conexion != self.sin_conexion or nueva != self.ultima_sync:
            self.sin_conexion = sin_conexion
            self.ultima_sync = nueva
            self.version_estado += 1

    def ping(self) -> bool:
        """True si el servidor responde (aunque sea con un error HTTP)."""
        try:
            httpx.get(f"{BASE_URL}/me", headers=self._headers(), timeout=5)
        except httpx.HTTPError:
            self._cambiar_estado(True)
            return False
        self._cambiar_estado(False)
        return True

    # ---------- Peticiones ----------
    def _headers(self):
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def request(self, method, path, params=None, json=None):
        es_lectura = method.upper() == "GET"
        try:
            resp = httpx.request(
                method, f"{BASE_URL}{path}",
                headers=self._headers(), params=params,
                json=json, timeout=TIMEOUT,
            )
        except httpx.HTTPError:
            if es_lectura:
                guardado = self._leer_cache(path, params)
                if guardado:
                    datos, actualizado = guardado
                    self._cambiar_estado(True, actualizado)
                    return datos
            self._cambiar_estado(True)
            if es_lectura:
                raise ApiError(0, "Sin conexión y sin datos guardados para esta consulta.")
            raise ApiError(0, "No hay conexión con el servidor. Intenta de nuevo.")

        try:
            data = resp.json()
        except ValueError:
            data = {}

        if resp.status_code >= 400:
            self._cambiar_estado(False)
            raise ApiError(resp.status_code,
                           data.get("message", "Error del servidor."),
                           data.get("errors"))

        if es_lectura:
            ahora = datetime.datetime.now().isoformat(timespec="seconds")
            self._guardar_cache(path, params, data, ahora)
            self._cambiar_estado(False, ahora)
        else:
            self._cambiar_estado(False)
        return data

    def login(self, email, password):
        data = self.request("POST", "/login", json={
            "email": email, "password": password, "device_name": DEVICE_NAME,
        })
        self.token = data["token"]
        self.usuario_id = data["user"]["id"]
        return data["user"]

    def register(self, name, email, password, confirmacion, acepta_terminos):
        data = self.request("POST", "/register", json={
            "name": name,
            "email": email,
            "password": password,
            "password_confirmation": confirmacion,
            "accept_terms": acepta_terminos,
            "device_name": DEVICE_NAME,
        })
        self.token = data["token"]
        self.usuario_id = data["user"]["id"]
        return data["user"]

    def logout(self):
        try:
            self.request("POST", "/logout")
        finally:
            self.token = None


api = ApiClient()  # un solo cliente para toda la app