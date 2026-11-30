"""Funciones para la persistencia de movimientos financieros en JSON."""

import json
from pathlib import Path

RUTA_ARCHIVO = (
    Path(__file__).resolve().parent / "datos" / "movimientos.json"
)


def cargar_movimientos() -> list:
    """
    Recupera los movimientos almacenados en el archivo JSON.

    Si el archivo no existe, devuelve una lista vacía.

    Returns:
        list: Lista de movimientos financieros.

    Raises:
        OSError: Si no se puede leer el archivo.
        ValueError: Si el contenido del archivo es inválido.
    """
    try:
        with RUTA_ARCHIVO.open("r", encoding="utf-8") as archivo:
            movimientos = json.load(archivo)

    except FileNotFoundError:
        return []

    if not isinstance(movimientos, list):
        raise ValueError("El archivo debe contener una lista.")

    campos = {
        "id": int,
        "tipo": str,
        "descripcion": str,
        "categoria": str,
        "monto_centavos": int,
        "fecha": str,
    }

    for movimiento in movimientos:
        if not isinstance(movimiento, dict):
            raise ValueError("Se encontró un movimiento inválido.")

        for campo, tipo_dato in campos.items():
            if type(movimiento.get(campo)) is not tipo_dato:
                raise ValueError(f"Campo inválido: {campo}")

    return movimientos


def guardar_movimientos(movimientos: list) -> None:
    """
    Guarda los movimientos financieros en un archivo JSON.

    Args:
        movimientos (list): Lista de movimientos a guardar.

    Raises:
        OSError: Si no se puede escribir el archivo.
    """
    RUTA_ARCHIVO.parent.mkdir(parents=True, exist_ok=True)

    ruta_temporal = RUTA_ARCHIVO.with_suffix(".tmp")

    with ruta_temporal.open("w", encoding="utf-8") as archivo:
        json.dump(
            movimientos,
            archivo,
            indent=4,
            ensure_ascii=False,
        )

    ruta_temporal.replace(RUTA_ARCHIVO)