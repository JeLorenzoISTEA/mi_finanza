"""Funciones para administrar los movimientos financieros."""

from datetime import date


def generar_id(movimientos: list) -> int:
    """
    Genera un identificador para un nuevo movimiento.

    Args:
        movimientos (list): Lista de movimientos registrados.

    Returns:
        int: Identificador disponible.
    """
    mayor_id = 0

    for movimiento in movimientos:
        if movimiento["id"] > mayor_id:
            mayor_id = movimiento["id"]

    return mayor_id + 1


def registrar_movimiento(
    movimientos: list,
    tipo: str,
    descripcion: str,
    categoria: str,
    monto_centavos: int,
) -> dict:
    """
    Registra un nuevo movimiento financiero.

    Args:
        movimientos (list): Lista de movimientos registrados.
        tipo (str): Tipo de movimiento, ingreso o gasto.
        descripcion (str): Descripción del movimiento.
        categoria (str): Categoría del movimiento.
        monto_centavos (int): Importe expresado en centavos.

    Returns:
        dict: Movimiento registrado.
    """
    movimiento = {
        "id": generar_id(movimientos),
        "tipo": tipo,
        "descripcion": descripcion,
        "categoria": categoria,
        "monto_centavos": monto_centavos,
        "fecha": date.today().isoformat(),
    }

    movimientos.append(movimiento)

    return movimiento


def buscar_movimiento(
    movimientos: list,
    id_movimiento: int,
) -> dict | None:
    """
    Busca un movimiento mediante su identificador.

    Args:
        movimientos (list): Lista de movimientos registrados.
        id_movimiento (int): Identificador del movimiento.

    Returns:
        dict | None: Movimiento encontrado o None si no existe.
    """
    for movimiento in movimientos:
        if movimiento["id"] == id_movimiento:
            return movimiento

    return None


def editar_movimiento(
    movimientos: list,
    id_movimiento: int,
    descripcion: str,
    categoria: str,
    monto_centavos: int,
) -> bool:
    """
    Modifica los datos de un movimiento existente.

    Args:
        movimientos (list): Lista de movimientos registrados.
        id_movimiento (int): Identificador del movimiento.
        descripcion (str): Nueva descripción.
        categoria (str): Nueva categoría.
        monto_centavos (int): Nuevo importe en centavos.

    Returns:
        bool: True si se modificó, False si no existe.
    """
    for indice, movimiento in enumerate(movimientos):
        if movimiento["id"] == id_movimiento:
            movimiento_editado = movimiento.copy()

            movimiento_editado["descripcion"] = descripcion
            movimiento_editado["categoria"] = categoria
            movimiento_editado["monto_centavos"] = monto_centavos

            movimientos[indice] = movimiento_editado

            return True

    return False


def eliminar_movimiento(
    movimientos: list,
    id_movimiento: int,
) -> bool:
    """
    Elimina un movimiento mediante su identificador.

    Args:
        movimientos (list): Lista de movimientos registrados.
        id_movimiento (int): Identificador del movimiento.

    Returns:
        bool: True si se eliminó, False si no existe.
    """
    movimiento = buscar_movimiento(movimientos, id_movimiento)

    if movimiento is None:
        return False

    movimientos.remove(movimiento)

    return True