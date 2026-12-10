import httpx

from config import BASE_URL, DEVICE_NAME, TIMEOUT
from services import conexion, telemetria


class ApiError(Exception):
    """status: 401, 403, 422... o 0 si no hay conexión."""

    def __init__(self, status, message, errors=None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.errors = errors or {}


class ApiClient:
    def __init__(self):
        self.token = None

    def _headers(self):
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        return headers

    def request(self, method, path, params=None, json=None):
        try:
            resp = httpx.request(
                method, BASE_URL + path,
                headers=self._headers(), params=params,
                json=json, timeout=TIMEOUT,
            )
        except httpx.HTTPError as error:
            conexion.marcar(False)
            contexto = {"metodo": method, "ruta": path}
            telemetria.capturar(error, contexto)
            telemetria.registrar("Sin conexión con la API", "warning", contexto)
            raise ApiError(0, "No hay conexión con el servidor. Intenta de nuevo.")

        conexion.marcar(True)

        try:
            data = resp.json()
        except ValueError:
            data = {}

        if resp.status_code >= 500:
            contexto = {
                "metodo": method,
                "ruta": path,
                "status": resp.status_code,
                "detalle": str(data)[:300],
            }
            telemetria.registrar("Error del servidor en la API", "error", contexto)
            telemetria.capturar(
                RuntimeError("API " + str(resp.status_code) + " en " + path),
                contexto,
            )

        if resp.status_code >= 400:
            raise ApiError(resp.status_code,
                           data.get("message", "Error del servidor."),
                           data.get("errors"))
        return data

    def login(self, email, password):
        data = self.request("POST", "/login", json={
            "email": email, "password": password, "device_name": DEVICE_NAME,
        })
        self.token = data["token"]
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
        return data["user"]

    def logout(self):
        try:
            self.request("POST", "/logout")
        finally:
            self.token = None


api = ApiClient()  # un solo cliente para toda la app
