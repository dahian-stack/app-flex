"""Copia local (SQLite) de los datos que la app descarga de la API.

Se guarda en el almacenamiento propio de la app. Si no existe, se usa una
carpeta oculta en el perfil del usuario (util en escritorio).
"""

import json
import os
import sqlite3
import threading
from contextlib import closing
from datetime import datetime, timezone

_lock = threading.Lock()
_ruta = None


def directorio() -> str:
    base = os.getenv("FLET_APP_STORAGE_DATA") or os.path.join(
        os.path.expanduser("~"), ".mediapro"
    )
    os.makedirs(base, exist_ok=True)
    return base


def ruta() -> str:
    global _ruta
    if _ruta is None:
        _ruta = os.path.join(directorio(), "mediapro.db")
    return _ruta


def _abrir() -> sqlite3.Connection:
    con = sqlite3.connect(ruta())
    con.execute(
        "CREATE TABLE IF NOT EXISTS cache ("
        "clave TEXT PRIMARY KEY, "
        "contenido TEXT NOT NULL, "
        "actualizado TEXT NOT NULL)"
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS meta ("
        "clave TEXT PRIMARY KEY, "
        "valor TEXT NOT NULL)"
    )
    return con


def inicializar():
    """Crea la base y las tablas si no existen."""
    with _lock, closing(_abrir()) as con:
        con.commit()


def guardar_cache(clave: str, datos):
    with _lock, closing(_abrir()) as con:
        con.execute(
            "INSERT INTO cache (clave, contenido, actualizado) VALUES (?, ?, ?) "
            "ON CONFLICT(clave) DO UPDATE SET "
            "contenido = excluded.contenido, actualizado = excluded.actualizado",
            (clave, json.dumps(datos, ensure_ascii=False), _ahora()),
        )
        con.commit()


def leer_cache(clave: str):
    with _lock, closing(_abrir()) as con:
        fila = con.execute(
            "SELECT contenido FROM cache WHERE clave = ?", (clave,)
        ).fetchone()
    return json.loads(fila[0]) if fila else None


def marcar_sincronizacion():
    with _lock, closing(_abrir()) as con:
        con.execute(
            "INSERT INTO meta (clave, valor) VALUES ('ultima_sync', ?) "
            "ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor",
            (_ahora(),),
        )
        con.commit()


def ultima_sincronizacion():
    with _lock, closing(_abrir()) as con:
        fila = con.execute(
            "SELECT valor FROM meta WHERE clave = 'ultima_sync'"
        ).fetchone()
    return fila[0] if fila else None


def borrar_todo():
    """Se usa al cerrar sesion: no deja datos del usuario en el telefono."""
    with _lock, closing(_abrir()) as con:
        con.execute("DELETE FROM cache")
        con.execute("DELETE FROM meta")
        con.commit()


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
