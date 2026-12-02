"""Funciones para validar los datos ingresados en MiFinanza."""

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