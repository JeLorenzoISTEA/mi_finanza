"""Funciones para calcular estadísticas financieras de MiFinanza."""

from datetime import date
from decimal import Decimal

from validaciones import normalizar_categoria


def calcular_resumen_mensual(
    movimientos: list,
    anio: int,
    mes: int,
) -> dict:
    """
    Calcula el resumen financiero de un período mensual.

    Args:
        movimientos (list): Lista de movimientos registrados.
        anio (int): Año que se desea consultar.
        mes (int): Mes que se desea consultar.

    Returns:
        dict: Ingresos, gastos, saldo, ahorro y gastos por categoría.

    Raises:
        ValueError: Si el período o los datos son inválidos.
    """
    date(anio, mes, 1)

    ingresos = 0
    gastos = 0
    cantidad_movimientos = 0
    gastos_por_categoria = {}

    for movimiento in movimientos:
        fecha = date.fromisoformat(movimiento["fecha"])

        if fecha.year != anio or fecha.month != mes:
            continue

        monto = movimiento["monto_centavos"]
        tipo = movimiento["tipo"]

        if monto <= 0:
            raise ValueError("Se encontró un importe inválido.")

        if tipo == "ingreso":
            ingresos += monto

        elif tipo == "gasto":
            gastos += monto
            categoria = normalizar_categoria(movimiento["categoria"])

            if categoria not in gastos_por_categoria:
                gastos_por_categoria[categoria] = 0

            gastos_por_categoria[categoria] += monto

        else:
            raise ValueError("Se encontró un tipo de movimiento inválido.")

        cantidad_movimientos += 1

    saldo = ingresos - gastos

    if ingresos > 0:
        porcentaje_ahorro = Decimal(saldo) * 100 / ingresos
    else:
        porcentaje_ahorro = None

    return {
        "ingresos_centavos": ingresos,
        "gastos_centavos": gastos,
        "saldo_centavos": saldo,
        "porcentaje_ahorro": porcentaje_ahorro,
        "cantidad_movimientos": cantidad_movimientos,
        "gastos_por_categoria": gastos_por_categoria,
    }
