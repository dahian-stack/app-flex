import datetime
import json
import os
import sqlite3
import tempfile


def _carpeta_datos() -> str:
    """Busca una carpeta donde se pueda escribir (en el celular, la de la app)."""
    candidatos = [
        os.getenv("FLET_APP_STORAGE_DATA"),
        os.path.join(os.path.expanduser("~"), ".mediapro"),
        os.path.join(tempfile.gettempdir(), "mediapro"),
    ]
    for carpeta in candidatos:
        if not carpeta:
            continue
        try:
            os.makedirs(carpeta, exist_ok=True)
            prueba = os.path.join(carpeta, ".escritura")
            with open(prueba, "w") as archivo:
                archivo.write("ok")
            return carpeta
        except OSError:
            continue
    raise RuntimeError("No hay una carpeta donde guardar la base de datos local.")


class CacheLocal:
    """Copia local (SQLite) de las respuestas de la API, por usuario."""

    def __init__(self):
        self.ruta = os.path.join(_carpeta_datos(), "mediapro.db")
        self._ejecutar(
            "CREATE TABLE IF NOT EXISTS cache ("
            "usuario_id INTEGER NOT NULL, "
            "clave TEXT NOT NULL, "
            "datos TEXT NOT NULL, "
            "actualizado TEXT NOT NULL, "
            "PRIMARY KEY (usuario_id, clave))"
        )

    def _ejecutar(self, sql: str, params: tuple = ()):
        # Una conexión por operación: las peticiones corren en hilos distintos.
        conexion = sqlite3.connect(self.ruta, timeout=10)
        try:
            cursor = conexion.execute(sql, params)
            conexion.commit()
            return cursor.fetchall()
        finally:
            conexion.close()

    def guardar(self, usuario_id: int, clave: str, datos, actualizado: str | None = None):
        actualizado = actualizado or datetime.datetime.now().isoformat(timespec="seconds")
        self._ejecutar(
            "INSERT OR REPLACE INTO cache (usuario_id, clave, datos, actualizado) VALUES (?, ?, ?, ?)",
            (usuario_id, clave, json.dumps(datos, ensure_ascii=False), actualizado),
        )

    def leer(self, usuario_id: int, clave: str):
        """Devuelve (datos, fecha de actualización) o None si no hay copia."""
        filas = self._ejecutar(
            "SELECT datos, actualizado FROM cache WHERE usuario_id = ? AND clave = ?",
            (usuario_id, clave),
        )
        if not filas:
            return None
        return json.loads(filas[0][0]), filas[0][1]

    def borrar_usuario(self, usuario_id: int):
        """Elimina únicamente la caché del usuario que cierra sesión."""
        self._ejecutar(
            "DELETE FROM cache WHERE usuario_id = ?",
            (usuario_id,),
        )

    def borrar_todo(self):

        self._ejecutar("DELETE FROM cache")