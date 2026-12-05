"""Funciones para administrar objetivos de ahorro y calcular su progreso."""

from datetime import date
from decimal import Decimal


def buscar_objetivo(objetivos: list, id_objetivo: int) -> dict | None:
    """
    Busca un objetivo mediante su identificador.

    Args:
        objetivos (list): Objetivos registrados.
        id_objetivo (int): Identificador del objetivo.

    Returns:
        dict | None: Objetivo encontrado o None si no existe.
    """
    for objetivo in objetivos:
        if objetivo["id"] == id_objetivo:
            return objetivo

    return None


def validar_objetivo(nombre: str, meta_centavos: int) -> None:
    """
    Comprueba el nombre y el importe de la meta.

    Args:
        nombre (str): Nombre del objetivo.
        meta_centavos (int): Meta expresada en centavos.

    Raises:
        ValueError: Si el nombre o el importe son inválidos.
    """
    if not nombre.strip():
        raise ValueError("El nombre del objetivo no puede estar vacío.")

    if type(meta_centavos) is not int or meta_centavos <= 0:
        raise ValueError("La meta debe ser un importe positivo.")


def crear_objetivo(
    objetivos: list, nombre: str, meta_centavos: int
) -> list:
    """
    Agrega un objetivo sin modificar la lista original.

    Args:
        objetivos (list): Objetivos registrados.
        nombre (str): Nombre del nuevo objetivo.
        meta_centavos (int): Importe que se desea alcanzar.

    Returns:
        list: Lista con el nuevo objetivo incorporado.

    Raises:
        ValueError: Si los datos del objetivo son inválidos.
    """
    validar_objetivo(nombre, meta_centavos)
    mayor_id = 0

    for objetivo in objetivos:
        if objetivo["id"] > mayor_id:
            mayor_id = objetivo["id"]

    nuevo = {
        "id": mayor_id + 1,
        "nombre": nombre.strip(),
        "meta_centavos": meta_centavos,
        "aportes": [],
    }

    copia = objetivos.copy()
    copia.append(nuevo)

    return copia


def editar_objetivo(
    objetivos: list, id_objetivo: int, nombre: str, meta_centavos: int
) -> list | None:
    """
    Modifica el nombre y la meta, conservando los aportes anteriores.

    Args:
        objetivos (list): Objetivos registrados.
        id_objetivo (int): Identificador del objetivo.
        nombre (str): Nuevo nombre.
        meta_centavos (int): Nuevo importe objetivo.

    Returns:
        list | None: Lista actualizada o None si no existe el objetivo.

    Raises:
        ValueError: Si los nuevos datos son inválidos.
    """
    validar_objetivo(nombre, meta_centavos)
    copia = objetivos.copy()

    for indice, objetivo in enumerate(copia):
        if objetivo["id"] == id_objetivo:
            actualizado = objetivo.copy()
            actualizado["nombre"] = nombre.strip()
            actualizado["meta_centavos"] = meta_centavos
            copia[indice] = actualizado
            return copia

    return None


def registrar_aporte(
    objetivos: list, id_objetivo: int, monto_centavos: int
) -> list | None:
    """
    Registra un aporte con la fecha actual sin alterar los datos originales.

    Args:
        objetivos (list): Objetivos registrados.
        id_objetivo (int): Identificador del objetivo.
        monto_centavos (int): Importe ahorrado en centavos.

    Returns:
        list | None: Lista actualizada o None si no existe el objetivo.

    Raises:
        ValueError: Si el aporte no es un importe positivo.
    """
    if type(monto_centavos) is not int or monto_centavos <= 0:
        raise ValueError("El aporte debe ser un importe positivo.")

    copia = objetivos.copy()

    for indice, objetivo in enumerate(copia):
        if objetivo["id"] == id_objetivo:
            actualizado = objetivo.copy()
            aportes = objetivo["aportes"].copy()
            aportes.append({
                "fecha": date.today().isoformat(),
                "monto_centavos": monto_centavos,
            })
            actualizado["aportes"] = aportes
            copia[indice] = actualizado
            return copia

    return None


def eliminar_objetivo(objetivos: list, id_objetivo: int) -> list | None:
    """
    Elimina un objetivo y su historial sin modificar la lista original.

    Args:
        objetivos (list): Objetivos registrados.
        id_objetivo (int): Identificador del objetivo.

    Returns:
        list | None: Lista actualizada o None si no existe el objetivo.
    """
    objetivo = buscar_objetivo(objetivos, id_objetivo)

    if objetivo is None:
        return None

    copia = objetivos.copy()
    copia.remove(objetivo)

    return copia


def calcular_progreso(objetivo: dict) -> dict:
    """
    Calcula el ahorro acumulado y el avance de un objetivo.

    Args:
        objetivo (dict): Objetivo con meta y aportes registrados.

    Returns:
        dict: Ahorro acumulado, importe faltante, porcentaje y estado.
    """
    ahorrado = 0

    for aporte in objetivo["aportes"]:
        ahorrado += aporte["monto_centavos"]

    meta = objetivo["meta_centavos"]
    faltante = max(meta - ahorrado, 0)
    porcentaje = Decimal(ahorrado) * 100 / meta
    estado = "Alcanzado" if ahorrado >= meta else "En progreso"

    return {
        "ahorrado_centavos": ahorrado,
        "faltante_centavos": faltante,
        "porcentaje": porcentaje,
        "estado": estado,
    }
