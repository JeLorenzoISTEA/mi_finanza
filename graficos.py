"""Genera gráficos financieros con Matplotlib y los guarda en PNG."""

from pathlib import Path

import matplotlib
import pandas as pd

# El backend Agg permite crear imágenes sin abrir una ventana gráfica.
matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402


RUTA_GRAFICOS = Path(__file__).resolve().parent / "reportes" / "graficos"


def _pesos(valor: float, _posicion: int) -> str:
    """
    Formatea las etiquetas monetarias de los ejes.

    Args:
        valor (float): Importe en pesos.
        _posicion (int): Posición de la marca en el eje.

    Returns:
        str: Importe con formato monetario argentino.
    """
    return f"${valor:,.2f}".replace(",", "X").replace(
        ".", ","
    ).replace("X", ".")


def _guardar(figura: Figure, nombre: str) -> Path:
    """
    Guarda una figura en PNG y libera sus recursos.

    Args:
        figura (Figure): Figura de Matplotlib.
        nombre (str): Nombre fijo del archivo de salida.

    Returns:
        Path: Ruta de la imagen generada.

    Raises:
        OSError: Si falla la escritura del archivo.
    """
    ruta = RUTA_GRAFICOS / nombre
    temporal = ruta.with_suffix(".tmp")

    try:
        RUTA_GRAFICOS.mkdir(parents=True, exist_ok=True)
        figura.tight_layout()
        figura.savefig(temporal, format="png", dpi=150)
        temporal.replace(ruta)
    finally:
        plt.close(figura)

    return ruta


def grafico_gastos(categorias: pd.Series, periodo: str) -> Path:
    """
    Grafica los gastos agrupados por categoría.

    Args:
        categorias (pd.Series): Gastos por categoría en centavos.
        periodo (str): Mes consultado en formato AAAA-MM.

    Returns:
        Path: Archivo PNG generado.
    """
    # La conversión a float se usa solo para representar los datos.
    montos = categorias.astype(float) / 100
    figura, eje = plt.subplots(
        figsize=(10, max(4, len(categorias) * 0.45 + 2))
    )
    posiciones = list(range(len(categorias)))
    eje.barh(posiciones, montos, color="#3276A8")
    eje.set_yticks(posiciones, categorias.index, parse_math=False)
    eje.invert_yaxis()
    eje.set_title(f"Gastos por categoría - {periodo}")
    eje.set_xlabel("Importe en pesos")
    eje.xaxis.set_major_formatter(FuncFormatter(_pesos))
    eje.grid(axis="x", alpha=0.2)

    return _guardar(figura, f"gastos_{periodo}.png")


def grafico_ingresos_gastos(totales: pd.Series, periodo: str) -> Path:
    """
    Compara ingresos y gastos del mes seleccionado.

    Args:
        totales (pd.Series): Ingresos y gastos en centavos.
        periodo (str): Mes consultado en formato AAAA-MM.

    Returns:
        Path: Archivo PNG generado.
    """
    montos = totales.astype(float) / 100
    figura, eje = plt.subplots(figsize=(8, 5))
    eje.bar(
        ["Ingresos", "Gastos"], montos,
        color=["#27856A", "#C66A37"],
    )
    eje.set_title(f"Ingresos y gastos - {periodo}")
    eje.set_ylabel("Importe en pesos")
    eje.yaxis.set_major_formatter(FuncFormatter(_pesos))
    eje.grid(axis="y", alpha=0.2)

    return _guardar(figura, f"ingresos_gastos_{periodo}.png")


def grafico_evolucion(evolucion: pd.DataFrame, anio: int) -> Path:
    """
    Representa la evolución mensual de ingresos, gastos y saldo.

    Args:
        evolucion (pd.DataFrame): Totales por mes en centavos.
        anio (int): Año consultado.

    Returns:
        Path: Archivo PNG generado.
    """
    pesos = evolucion.astype(float) / 100
    figura, eje = plt.subplots(figsize=(11, 5))
    eje.plot(
        pesos.index, pesos["ingreso"], marker="o",
        label="Ingresos", color="#27856A",
    )
    eje.plot(
        pesos.index, pesos["gasto"], marker="s",
        label="Gastos", color="#C66A37",
    )
    eje.plot(
        pesos.index, pesos["saldo"], marker="^",
        label="Saldo mensual", color="#3276A8",
    )
    eje.axhline(0, color="gray", linewidth=1)
    eje.set_title(f"Evolución financiera mensual - {anio}")
    eje.set_ylabel("Importe en pesos")
    eje.yaxis.set_major_formatter(FuncFormatter(_pesos))
    eje.grid(axis="y", alpha=0.2)
    eje.legend()

    return _guardar(figura, f"evolucion_{anio}.png")


def grafico_objetivos(datos: pd.DataFrame) -> Path:
    """
    Compara la meta y el ahorro acumulado de cada objetivo.

    Args:
        datos (pd.DataFrame): Objetivos, metas y ahorros en centavos.

    Returns:
        Path: Archivo PNG generado.
    """
    figura, eje = plt.subplots(
        figsize=(10, max(4, len(datos) * 0.65 + 2))
    )
    posiciones = list(range(len(datos)))
    metas = datos["meta_centavos"].astype(float) / 100
    ahorros = datos["ahorrado_centavos"].astype(float) / 100
    eje.barh(
        [i - 0.18 for i in posiciones], metas, height=0.35,
        label="Meta", color="#8996A5",
    )
    eje.barh(
        [i + 0.18 for i in posiciones], ahorros, height=0.35,
        label="Ahorrado", color="#27856A",
    )
    eje.set_yticks(posiciones, datos["objetivo"], parse_math=False)
    eje.invert_yaxis()
    eje.set_title("Progreso de los objetivos de ahorro")
    eje.set_xlabel("Importe en pesos")
    eje.xaxis.set_major_formatter(FuncFormatter(_pesos))
    eje.grid(axis="x", alpha=0.2)
    eje.legend()

    return _guardar(figura, "objetivos_ahorro.png")
