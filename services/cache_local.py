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

    raise RuntimeError(
        "No hay una carpeta donde guardar la base de datos local."
    )


class CacheLocal:
    """Caché SQLite y cola local de reportes pendientes por usuario."""

    def __init__(self):
        self.ruta = os.path.join(_carpeta_datos(), "mediapro.db")

        # Caché de respuestas de la API.
        self._ejecutar(
            "CREATE TABLE IF NOT EXISTS cache ("
            "usuario_id INTEGER NOT NULL, "
            "clave TEXT NOT NULL, "
            "datos TEXT NOT NULL, "
            "actualizado TEXT NOT NULL, "
            "PRIMARY KEY (usuario_id, clave))"
        )

        # Solicitudes de reportes pendientes de conexión.
        self._ejecutar(
            "CREATE TABLE IF NOT EXISTS reportes_pendientes ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "usuario_id INTEGER NOT NULL, "
            "tipo TEXT NOT NULL, "
            "filtros TEXT NOT NULL, "
            "creado TEXT NOT NULL)"
        )

    def _ejecutar(self, sql: str, params: tuple = ()):
        """Ejecuta una operación SQLite con una conexión independiente."""
        conexion = sqlite3.connect(self.ruta, timeout=10)
        try:
            cursor = conexion.execute(sql, params)
            conexion.commit()
            return cursor.fetchall()
        finally:
            conexion.close()

    # ---------------------------------------------------------
    # Caché de respuestas de la API
    # ---------------------------------------------------------

    def guardar(
        self,
        usuario_id: int,
        clave: str,
        datos,
        actualizado: str | None = None,
    ):
        actualizado = actualizado or datetime.datetime.now().isoformat(
            timespec="seconds"
        )

        self._ejecutar(
            "INSERT OR REPLACE INTO cache "
            "(usuario_id, clave, datos, actualizado) VALUES (?, ?, ?, ?)",
            (
                usuario_id,
                clave,
                json.dumps(datos, ensure_ascii=False),
                actualizado,
            ),
        )

    def leer(self, usuario_id: int, clave: str):
        """Devuelve (datos, fecha de actualización) o None si no hay copia."""
        filas = self._ejecutar(
            "SELECT datos, actualizado FROM cache "
            "WHERE usuario_id = ? AND clave = ?",
            (usuario_id, clave),
        )

        if not filas:
            return None

        return json.loads(filas[0][0]), filas[0][1]

    def borrar_usuario(self, usuario_id: int):
        """Elimina únicamente la caché del usuario."""
        self._ejecutar(
            "DELETE FROM cache WHERE usuario_id = ?",
            (usuario_id,),
        )

    def borrar_todo(self):
        """Elimina toda la caché."""
        self._ejecutar("DELETE FROM cache")

    # ---------------------------------------------------------
    # Cola de reportes pendientes (Excel y PDF)
    # ---------------------------------------------------------

    def encolar_reporte(
        self,
        usuario_id: int,
        tipo: str,
        filtros: dict,
    ):
        """Guarda una solicitud de reporte para generarla después."""
        if tipo not in {"excel", "pdf"}:
            raise ValueError("El formato debe ser excel o pdf.")

        creado = datetime.datetime.now().isoformat(timespec="seconds")

        self._ejecutar(
            "INSERT INTO reportes_pendientes "
            "(usuario_id, tipo, filtros, creado) VALUES (?, ?, ?, ?)",
            (
                usuario_id,
                tipo,
                json.dumps(filtros, ensure_ascii=False),
                creado,
            ),
        )

    def listar_reportes_pendientes(self, usuario_id: int):
        """Lista las solicitudes pendientes de un usuario."""
        filas = self._ejecutar(
            "SELECT id, tipo, filtros, creado "
            "FROM reportes_pendientes "
            "WHERE usuario_id = ? ORDER BY id",
            (usuario_id,),
        )

        return [
            {
                "id": fila[0],
                "tipo": fila[1],
                "filtros": json.loads(fila[2]),
                "creado": fila[3],
            }
            for fila in filas
        ]

    def eliminar_reporte_pendiente(
        self,
        reporte_id: int,
        usuario_id: int,
    ):
        """Elimina una solicitud después de procesarla correctamente."""
        self._ejecutar(
            "DELETE FROM reportes_pendientes "
            "WHERE id = ? AND usuario_id = ?",
            (reporte_id, usuario_id),
        )
