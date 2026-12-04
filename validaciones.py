"""Funciones para validar los datos ingresados en MiFinanza."""

from datetime import date
from decimal import Decimal, InvalidOperation


def convertir_monto(entrada: str) -> int:
    """
    Valida y convierte un importe monetario a centavos.

    Args:
        entrada (str): Importe ingresado por el usuario.

    Returns:
        int: Importe expresado en centavos.

    Raises:
        ValueError: Si el importe ingresado no es válido.
    """
    try:
        monto = Decimal(entrada.strip().replace(",", "."))
    except InvalidOperation as error:
        raise ValueError("Ingrese un monto numérico.") from error

    if not monto.is_finite() or monto <= 0:
        raise ValueError("El monto debe ser positivo y finito.")

    if monto > Decimal("999999999999.99"):
        raise ValueError("El monto es demasiado grande.")

    if monto != monto.quantize(Decimal("0.01")):
        raise ValueError("Ingrese como máximo dos decimales.")

    return int(monto * 100)


def convertir_id(entrada: str) -> int:
    """
    Valida y convierte el identificador ingresado.

    Args:
        entrada (str): Identificador ingresado por el usuario.

    Returns:
        int: Identificador válido o cero para cancelar.

    Raises:
        ValueError: Si el identificador no es válido.
    """
    try:
        id_movimiento = int(entrada)
    except ValueError as error:
        raise ValueError("Ingrese un número entero.") from error

    if id_movimiento < 0:
        raise ValueError("El ID no puede ser negativo.")

    return id_movimiento


def convertir_periodo(entrada: str) -> tuple[int, int]:
    """
    Valida y convierte un período con formato AAAA-MM.

    Args:
        entrada (str): Período ingresado por el usuario.

    Returns:
        tuple: Año y mes del período seleccionado.

    Raises:
        ValueError: Si el período no es válido.
    """
    entrada = entrada.strip()

    try:
        if len(entrada) != 7:
            raise ValueError()

        fecha = date.fromisoformat(entrada + "-01")
    except ValueError as error:
        raise ValueError(
            "Ingrese un período válido con formato AAAA-MM."
        ) from error

    return fecha.year, fecha.month


def normalizar_categoria(categoria: str) -> str:
    """
    Normaliza una categoría para comparar y agrupar movimientos.

    Args:
        categoria (str): Nombre de la categoría.

    Returns:
        str: Nombre sin espacios sobrantes ni distinción de mayúsculas.

    Raises:
        ValueError: Si la categoría está vacía.
    """
    nombre = " ".join(categoria.split()).casefold()

    if not nombre:
        raise ValueError("La categoría no puede estar vacía.")

    return nombre
