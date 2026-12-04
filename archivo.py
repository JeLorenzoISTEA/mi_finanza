"""Funciones para persistir movimientos y presupuestos en JSON."""

import json
from pathlib import Path

from validaciones import convertir_periodo, normalizar_categoria

RUTA_ARCHIVO = Path(__file__).resolve().parent / "datos" / "movimientos.json"
RUTA_PRESUPUESTOS = RUTA_ARCHIVO.parent / "presupuestos.json"


def _cargar_lista(ruta: Path) -> list:
    """
    Lee una lista desde un archivo JSON.

    Args:
        ruta (Path): Ubicación del archivo.

    Returns:
        list: Registros almacenados o lista vacía si no existe.

    Raises:
        OSError: Si falla la lectura del archivo.
        ValueError: Si el contenido no es una lista JSON válida.
    """
    try:
        with ruta.open("r", encoding="utf-8") as archivo:
            registros = json.load(archivo)
    except FileNotFoundError:
        return []

    if not isinstance(registros, list):
        raise ValueError("El archivo debe contener una lista.")

    return registros


def _guardar_lista(ruta: Path, registros: list) -> None:
    """
    Guarda una lista mediante un archivo temporal.

    Args:
        ruta (Path): Ubicación del archivo definitivo.
        registros (list): Registros que se guardarán.

    Raises:
        OSError: Si falla la escritura o el reemplazo del archivo.
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta_temporal = ruta.with_suffix(".tmp")

    with ruta_temporal.open("w", encoding="utf-8") as archivo:
        json.dump(registros, archivo, indent=4, ensure_ascii=False)

    ruta_temporal.replace(ruta)


def cargar_movimientos() -> list:
    """
    Recupera los movimientos almacenados en el archivo JSON.

    Returns:
        list: Lista de movimientos financieros.

    Raises:
        OSError: Si no se puede leer el archivo.
        ValueError: Si el contenido del archivo es inválido.
    """
    movimientos = _cargar_lista(RUTA_ARCHIVO)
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
    _guardar_lista(RUTA_ARCHIVO, movimientos)


def cargar_presupuestos() -> list:
    """
    Recupera y valida los presupuestos guardados.

    Returns:
        list: Lista de presupuestos mensuales.

    Raises:
        OSError: Si no se puede leer el archivo.
        ValueError: Si los registros son inválidos o están duplicados.
    """
    presupuestos = _cargar_lista(RUTA_PRESUPUESTOS)
    claves = []

    for presupuesto in presupuestos:
        if not isinstance(presupuesto, dict):
            raise ValueError("Se encontró un presupuesto inválido.")

        periodo = presupuesto.get("periodo")
        categoria = presupuesto.get("categoria")
        limite = presupuesto.get("limite_centavos")

        if type(periodo) is not str or type(categoria) is not str:
            raise ValueError("Período o categoría inválidos.")

        if type(limite) is not int or limite <= 0:
            raise ValueError("El límite del presupuesto es inválido.")

        anio, mes = convertir_periodo(periodo)
        periodo_normalizado = f"{anio:04d}-{mes:02d}"
        nombre = normalizar_categoria(categoria)

        if periodo != periodo_normalizado or categoria != nombre:
            raise ValueError("El formato del presupuesto es inválido.")

        clave = (periodo, nombre)
        if clave in claves:
            raise ValueError("Se encontró un presupuesto duplicado.")

        claves.append(clave)

    return presupuestos


def guardar_presupuestos(presupuestos: list) -> None:
    """
    Guarda los presupuestos mensuales en un archivo JSON.

    Args:
        presupuestos (list): Lista de presupuestos a guardar.

    Raises:
        OSError: Si no se puede escribir el archivo.
    """
    _guardar_lista(RUTA_PRESUPUESTOS, presupuestos)
