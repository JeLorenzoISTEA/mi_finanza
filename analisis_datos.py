"""Procesa los datos financieros mediante DataFrame de Pandas."""

from datetime import date

import pandas as pd

from objetivos import calcular_progreso
from validaciones import normalizar_categoria


MESES = [
    "Ene", "Feb", "Mar", "Abr", "May", "Jun",
    "Jul", "Ago", "Sep", "Oct", "Nov", "Dic",
]


def crear_dataframe(movimientos: list) -> pd.DataFrame:
    """
    Convierte los movimientos en una tabla para su análisis.

    Args:
        movimientos (list): Movimientos financieros registrados.

    Returns:
        pd.DataFrame: Datos normalizados con año, mes y monto en centavos.

    Raises:
        ValueError: Si algún movimiento tiene datos inválidos.
    """
    registros = []

    for movimiento in movimientos:
        fecha = date.fromisoformat(movimiento["fecha"])
        tipo = movimiento["tipo"]
        monto = movimiento["monto_centavos"]

        if tipo not in ("ingreso", "gasto"):
            raise ValueError("Se encontró un tipo de movimiento inválido.")

        if type(monto) is not int or monto <= 0:
            raise ValueError("Se encontró un importe inválido.")

        registros.append({
            "anio": fecha.year,
            "mes": fecha.month,
            "tipo": tipo,
            "categoria": normalizar_categoria(movimiento["categoria"]),
            "monto_centavos": monto,
        })

    columnas = ["anio", "mes", "tipo", "categoria", "monto_centavos"]

    # Conserva enteros de Python, incluso si una suma supera int64.
    return pd.DataFrame(registros, columns=columnas, dtype=object)


def filtrar_periodo(
    datos: pd.DataFrame, anio: int, mes: int
) -> pd.DataFrame:
    """
    Selecciona los movimientos de un período mensual.

    Args:
        datos (pd.DataFrame): Tabla de movimientos.
        anio (int): Año seleccionado.
        mes (int): Mes seleccionado.

    Returns:
        pd.DataFrame: Movimientos del mes seleccionado.
    """
    date(anio, mes, 1)
    return datos[(datos["anio"] == anio) & (datos["mes"] == mes)]


def gastos_por_categoria(datos: pd.DataFrame) -> pd.Series:
    """
    Agrupa y suma los gastos por categoría.

    Args:
        datos (pd.DataFrame): Movimientos del período elegido.

    Returns:
        pd.Series: Total en centavos por categoría, de mayor a menor.
    """
    gastos = datos[datos["tipo"] == "gasto"]
    return (
        gastos.groupby("categoria")["monto_centavos"]
        .sum()
        .sort_values(ascending=False)
    )


def totales_por_tipo(datos: pd.DataFrame) -> pd.Series:
    """
    Suma los ingresos y gastos del período seleccionado.

    Args:
        datos (pd.DataFrame): Movimientos del período elegido.

    Returns:
        pd.Series: Ingresos y gastos expresados en centavos.
    """
    totales = datos.groupby("tipo")["monto_centavos"].sum()
    return totales.reindex(["ingreso", "gasto"], fill_value=0)


def evolucion_anual(datos: pd.DataFrame, anio: int) -> pd.DataFrame:
    """
    Calcula ingresos, gastos y saldo de los doce meses de un año.

    Args:
        datos (pd.DataFrame): Tabla de movimientos.
        anio (int): Año seleccionado.

    Returns:
        pd.DataFrame: Ingresos, gastos y saldo mensual en centavos.
    """
    date(anio, 1, 1)
    datos_anuales = datos[datos["anio"] == anio]
    meses = range(1, 13)
    resultado = pd.DataFrame(index=meses)

    for tipo in ("ingreso", "gasto"):
        filtrados = datos_anuales[datos_anuales["tipo"] == tipo]
        totales = filtrados.groupby("mes")["monto_centavos"].sum()
        resultado[tipo] = totales.reindex(meses, fill_value=0)

    resultado["saldo"] = resultado["ingreso"] - resultado["gasto"]
    resultado.index = MESES

    return resultado


def datos_objetivos(objetivos: list) -> pd.DataFrame:
    """
    Prepara el progreso de los objetivos de ahorro.

    Args:
        objetivos (list): Objetivos de ahorro registrados.

    Returns:
        pd.DataFrame: Nombre, meta y ahorro acumulado en centavos.
    """
    registros = []

    for objetivo in objetivos:
        progreso = calcular_progreso(objetivo)
        registros.append({
            "objetivo": f'{objetivo["id"]}. {objetivo["nombre"]}',
            "meta_centavos": objetivo["meta_centavos"],
            "ahorrado_centavos": progreso["ahorrado_centavos"],
        })

    columnas = ["objetivo", "meta_centavos", "ahorrado_centavos"]
    return pd.DataFrame(registros, columns=columnas, dtype=object)
