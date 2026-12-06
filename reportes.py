"""Funciones para exportar información financiera en formato CSV."""

import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

from estadisticas import calcular_resumen_mensual
from objetivos import calcular_progreso
from presupuestos import calcular_control

RUTA_REPORTES = Path(__file__).resolve().parent / "reportes" / "csv"


def _monto_csv(centavos: int | None) -> str:
    """Convierta centavos a pesos sin separadores de miles.

    Args:
        centavos (int | None): Importe o None si no está disponible.

    Returns:
        str: Importe con coma decimal o cadena vacía.
    """
    if centavos is None:
        return ""

    return f"{Decimal(centavos) / 100:.2f}".replace(".", ",")


def _porcentaje_csv(porcentaje: Decimal | None) -> str:
    """Formatee un porcentaje sin el símbolo de porcentaje.

    Args:
        porcentaje (Decimal | None): Porcentaje o None.

    Returns:
        str: Porcentaje con dos decimales o cadena vacía.
    """
    if porcentaje is None:
        return ""

    return f"{porcentaje:.2f}".replace(".", ",")


def _texto_csv(texto: str) -> str:
    """Proteja textos del usuario frente a fórmulas de planillas.

    Args:
        texto (str): Texto que se desea exportar.

    Returns:
        str: Texto con prefijo de apóstrofo si puede ser una fórmula.
    """
    if texto.lstrip().startswith(("=", "+", "-", "@")) or texto.startswith(
        ("\t", "\r", "\n")
    ):
        return "'" + texto

    return texto


def _escribir_csv(nombre: str, encabezados: list, filas: list) -> Path:
    """Escriba un reporte CSV mediante un archivo temporal.

    Args:
        nombre (str): Nombre de archivo definido por la aplicación.
        encabezados (list): Nombres de las columnas.
        filas (list): Registros que se escribirán.

    Returns:
        Path: Ruta del CSV generado.

    Raises:
        OSError: Si falla la creación o escritura del archivo.
    """
    RUTA_REPORTES.mkdir(parents=True, exist_ok=True)
    ruta = RUTA_REPORTES / nombre
    temporal = ruta.with_suffix(".tmp")

    with temporal.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.writer(archivo, delimiter=";")
        escritor.writerow(encabezados)
        escritor.writerows(filas)

    temporal.replace(ruta)
    return ruta


def exportar_movimientos(movimientos: list, anio: int, mes: int) -> Path:
    """Exporte los movimientos del mes seleccionado.

    Args:
        movimientos (list): Movimientos financieros registrados.
        anio (int): Año seleccionado.
        mes (int): Mes seleccionado.

    Returns:
        Path: Ruta del archivo de movimientos.

    Raises:
        ValueError: Si el período o los movimientos son inválidos.
        OSError: Si falla la escritura del archivo.
    """
    # Reutiliza la validación de los movimientos del resumen mensual.
    calcular_resumen_mensual(movimientos, anio, mes)
    filas = []

    for movimiento in movimientos:
        fecha = date.fromisoformat(movimiento["fecha"])
        if fecha.year != anio or fecha.month != mes:
            continue

        filas.append([
            movimiento["id"], fecha.isoformat(), movimiento["tipo"],
            _texto_csv(movimiento["descripcion"]),
            _texto_csv(movimiento["categoria"]),
            _monto_csv(movimiento["monto_centavos"]),
        ])

    columnas = ["ID", "Fecha", "Tipo", "Descripción", "Categoría", "Monto ARS"]
    return _escribir_csv(
        f"movimientos_{anio:04d}-{mes:02d}.csv", columnas, filas
    )


def exportar_resumen(movimientos: list, anio: int, mes: int) -> Path:
    """Exporte los totales del resumen financiero mensual.

    Args:
        movimientos (list): Movimientos financieros registrados.
        anio (int): Año seleccionado.
        mes (int): Mes seleccionado.

    Returns:
        Path: Ruta del archivo de resumen.

    Raises:
        ValueError: Si el período o los movimientos son inválidos.
        OSError: Si falla la escritura del archivo.
    """
    resumen = calcular_resumen_mensual(movimientos, anio, mes)
    periodo = f"{anio:04d}-{mes:02d}"
    columnas = [
        "Período", "Ingresos ARS", "Gastos ARS", "Saldo ARS",
        "Ahorro (%)", "Cantidad de movimientos",
    ]
    filas = [[
        periodo,
        _monto_csv(resumen["ingresos_centavos"]),
        _monto_csv(resumen["gastos_centavos"]),
        _monto_csv(resumen["saldo_centavos"]),
        _porcentaje_csv(resumen["porcentaje_ahorro"]),
        resumen["cantidad_movimientos"],
    ]]

    return _escribir_csv(f"resumen_{periodo}.csv", columnas, filas)


def exportar_presupuestos(
    movimientos: list, presupuestos: list, anio: int, mes: int
) -> Path:
    """Exporte el control de presupuestos por categoría.

    Args:
        movimientos (list): Movimientos financieros registrados.
        presupuestos (list): Límites mensuales por categoría.
        anio (int): Año seleccionado.
        mes (int): Mes seleccionado.

    Returns:
        Path: Ruta del archivo de control de presupuestos.

    Raises:
        ValueError: Si el período o los movimientos son inválidos.
        OSError: Si falla la escritura del archivo.
    """
    periodo = f"{anio:04d}-{mes:02d}"
    resumen = calcular_resumen_mensual(movimientos, anio, mes)
    control = calcular_control(presupuestos, resumen, periodo)
    columnas = [
        "Período", "Categoría", "Límite ARS", "Gasto ARS",
        "Disponible ARS", "Consumo (%)", "Estado",
    ]
    filas = []

    for registro in control:
        filas.append([
            periodo,
            _texto_csv(registro["categoria"]),
            _monto_csv(registro["limite_centavos"]),
            _monto_csv(registro["gasto_centavos"]),
            _monto_csv(registro["disponible_centavos"]),
            _porcentaje_csv(registro["porcentaje"]),
            registro["estado"],
        ])

    return _escribir_csv(f"presupuestos_{periodo}.csv", columnas, filas)


def exportar_objetivos(objetivos: list) -> Path:
    """Exporte las metas y el progreso de todos los objetivos.

    Args:
        objetivos (list): Objetivos de ahorro registrados.

    Returns:
        Path: Ruta del archivo de objetivos.

    Raises:
        OSError: Si falla la escritura del archivo.
    """
    columnas = [
        "ID", "Objetivo", "Meta ARS", "Ahorrado ARS", "Faltante ARS",
        "Progreso (%)", "Cantidad de aportes", "Estado",
    ]
    filas = []

    for objetivo in objetivos:
        progreso = calcular_progreso(objetivo)
        filas.append([
            objetivo["id"], _texto_csv(objetivo["nombre"]),
            _monto_csv(objetivo["meta_centavos"]),
            _monto_csv(progreso["ahorrado_centavos"]),
            _monto_csv(progreso["faltante_centavos"]),
            _porcentaje_csv(progreso["porcentaje"]),
            len(objetivo["aportes"]), progreso["estado"],
        ])

    return _escribir_csv("objetivos_ahorro.csv", columnas, filas)
