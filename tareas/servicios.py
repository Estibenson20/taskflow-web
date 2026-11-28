"""Lógica de negocio de TaskFlow Web: leer y guardar tareas en un archivo JSON."""
import json
from pathlib import Path

from django.conf import settings

RUTA_DATOS: Path = settings.BASE_DIR / "datos" / "tareas.json"


def obtener_tareas() -> list[dict]:
    """Devuelve las tareas guardadas, o una lista vacía si aún no hay archivo."""
    try:
        with open(RUTA_DATOS, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        return []


def guardar_tareas(tareas: list[dict]) -> None:
    """Escribe la lista completa de tareas en el archivo JSON."""
    RUTA_DATOS.parent.mkdir(exist_ok=True)
    with open(RUTA_DATOS, "w", encoding="utf-8") as archivo:
        json.dump(tareas, archivo, ensure_ascii=False, indent=2)


def agregar_tarea(descripcion: str) -> None:
    """Crea una tarea pendiente con el siguiente id y la guarda de inmediato."""
    tareas = obtener_tareas()

    siguiente_id = 1
    for tarea in tareas:
        if tarea["id"] >= siguiente_id:
            siguiente_id = tarea["id"] + 1

    nueva = {
        "id": siguiente_id,
        "descripcion": descripcion,
        "completada": False,
    }
    tareas.append(nueva)
    guardar_tareas(tareas)