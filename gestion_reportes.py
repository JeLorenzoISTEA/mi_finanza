"""Coordina el menú de exportación de reportes financieros."""

import logging
from pathlib import Path

from archivo import cargar_objetivos, cargar_presupuestos
from interfaz import console, mostrar_menu_reportes, solicitar_periodo
from reportes import (
    exportar_movimientos,
    exportar_objetivos,
    exportar_presupuestos,
    exportar_resumen,
)

logger = logging.getLogger("mifinanza." + __name__)


def generar_reporte(movimientos: list, opcion: str) -> Path | None:
    """Genere el reporte seleccionado desde el menú.

    Args:
        movimientos (list): Movimientos financieros registrados.
        opcion (str): Opción válida elegida por el usuario.

    Returns:
        Path | None: Ruta del reporte o None si se cancela.

    Raises:
        OSError: Si falla la lectura o escritura de archivos.
        ValueError: Si los datos o la opción son inválidos.
    """
    if opcion == "4":
        return exportar_objetivos(cargar_objetivos())

    if opcion not in ("1", "2", "3"):
        raise ValueError("Opción de reporte inválida.")

    periodo = solicitar_periodo()
    if periodo is None:
        return None

    anio, mes = periodo

    if opcion == "1":
        return exportar_movimientos(movimientos, anio, mes)
    if opcion == "2":
        return exportar_resumen(movimientos, anio, mes)

    return exportar_presupuestos(
        movimientos, cargar_presupuestos(), anio, mes
    )


def gestionar_reportes(movimientos: list) -> None:
    """Administre las opciones del menú de exportación.

    Args:
        movimientos (list): Movimientos financieros registrados.
    """
    while True:
        mostrar_menu_reportes()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "0":
            return

        if opcion not in ("1", "2", "3", "4"):
            console.print("Opción inválida.", style="red")
        else:
            try:
                ruta = generar_reporte(movimientos, opcion)
            except (OSError, ValueError) as error:
                logger.error(
                    "No se pudo exportar reporte (opción %s): %s",
                    opcion, type(error).__name__,
                )
                console.print(
                    f"No se pudo exportar el reporte: {error}",
                    style="red", markup=False,
                )
            else:
                if ruta is not None:
                    logger.info("Reporte CSV exportado (opción %s).", opcion)
                    console.print(
                        f"Reporte generado correctamente: {ruta}",
                        style="green", markup=False,
                    )

        input("\nPresione Enter para continuar...")
        console.clear()
