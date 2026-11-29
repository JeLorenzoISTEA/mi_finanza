"""Funciones para administrar los movimientos financieros."""

from datetime import date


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
        "id": len(movimientos) + 1,
        "tipo": tipo,
        "descripcion": descripcion,
        "categoria": categoria,
        "monto_centavos": monto_centavos,
        "fecha": date.today().isoformat(),
    }

    movimientos.append(movimiento)

    return movimiento