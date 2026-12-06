"""Coordina el menú de estadísticas y la generación de gráficos."""

import logging
from pathlib import Path

from analisis_datos import (
    crear_dataframe,
    datos_objetivos,
    evolucion_anual,
    filtrar_periodo,
    gastos_por_categoria,
    totales_por_tipo,
)
from archivo import cargar_objetivos
from graficos import (
    grafico_evolucion,
    grafico_gastos,
    grafico_ingresos_gastos,
    grafico_objetivos,
)
from interfaz import (
    console,
    mostrar_menu_estadisticas,
    solicitar_anio,
    solicitar_periodo,
)


logger = logging.getLogger("mifinanza." + __name__)


def generar_grafico(movimientos: list, opcion: str) -> Path | None:
    """
    Genera el gráfico solicitado si hay datos disponibles.

    Args:
        movimientos (list): Movimientos financieros registrados.
        opcion (str): Opción elegida en el menú de estadísticas.

    Returns:
        Path | None: Ruta del gráfico o None si no se genera.

    Raises:
        ValueError: Si se encuentran datos inválidos.
        OSError: Si falla la lectura o escritura de archivos.
    """
    if opcion == "4":
        objetivos = cargar_objetivos()
        datos = datos_objetivos(objetivos)

        if datos.empty:
            console.print("No hay objetivos registrados.", style="yellow")
            return None

        return grafico_objetivos(datos)

    if opcion == "3":
        anio = solicitar_anio()
        if anio is None:
            return None

        datos = crear_dataframe(movimientos)
        if datos[datos["anio"] == anio].empty:
            console.print("No hay movimientos en ese año.", style="yellow")
            return None

        return grafico_evolucion(evolucion_anual(datos, anio), anio)

    periodo = solicitar_periodo()
    if periodo is None:
        return None

    anio, mes = periodo
    texto_periodo = f"{anio:04d}-{mes:02d}"
    datos = filtrar_periodo(crear_dataframe(movimientos), anio, mes)

    if datos.empty:
        console.print("No hay movimientos en ese mes.", style="yellow")
        return None

    if opcion == "1":
        categorias = gastos_por_categoria(datos)
        if categorias.empty:
            console.print("No hay gastos en ese mes.", style="yellow")
            return None

        return grafico_gastos(categorias, texto_periodo)

    return grafico_ingresos_gastos(totales_por_tipo(datos), texto_periodo)


def gestionar_estadisticas(movimientos: list) -> None:
    """
    Administra las opciones del menú de estadísticas.

    Args:
        movimientos (list): Movimientos financieros registrados.
    """
    while True:
        mostrar_menu_estadisticas()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "0":
            return

        if opcion not in ("1", "2", "3", "4"):
            console.print("Opción inválida.", style="red")
        else:
            try:
                ruta = generar_grafico(movimientos, opcion)
            except (OSError, ValueError, OverflowError) as error:
                logger.error(
                    "Error al generar gráfico: %s", type(error).__name__
                )
                console.print(
                    f"No se pudo generar el gráfico: {error}",
                    style="red", markup=False,
                )
            else:
                if ruta is not None:
                    logger.info("Gráfico generado (opción %s).", opcion)
                    console.print(
                        f"Gráfico generado correctamente: {ruta}",
                        style="green", markup=False,
                    )

        input("\nPresione Enter para continuar...")
        console.clear()
