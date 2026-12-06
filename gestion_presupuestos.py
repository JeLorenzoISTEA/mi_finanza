"""Coordina el menú y las operaciones de presupuestos mensuales."""

import logging

from archivo import cargar_presupuestos, guardar_presupuestos
from estadisticas import calcular_resumen_mensual
from interfaz import (
    confirmar_eliminacion,
    console,
    mostrar_control_presupuestos,
    mostrar_menu_presupuestos,
    solicitar_monto,
    solicitar_periodo,
)
from presupuestos import (
    buscar_presupuesto,
    calcular_control,
    eliminar_presupuesto,
    establecer_presupuesto,
)
from validaciones import normalizar_categoria


logger = logging.getLogger("mifinanza." + __name__)


def _guardar_cambio(presupuestos: list) -> bool:
    """
    Intenta guardar los presupuestos y comunica el resultado.

    Args:
        presupuestos (list): Lista actualizada de presupuestos.

    Returns:
        bool: True si se guardaron, False si hubo un error.
    """
    try:
        guardar_presupuestos(presupuestos)
    except OSError as error:
        logger.error("Error al guardar presupuestos: %s", type(error).__name__)
        console.print(
            f"No se pudo guardar el presupuesto: {error}",
            style="red",
            markup=False,
        )
        return False

    return True


def gestionar_alta(presupuestos: list, periodo: str) -> list:
    """
    Solicita y guarda un presupuesto nuevo o actualizado.

    Args:
        presupuestos (list): Presupuestos registrados.
        periodo (str): Mes seleccionado con formato AAAA-MM.

    Returns:
        list: Lista actualizada o lista original si no se guarda.
    """
    try:
        categoria = normalizar_categoria(input("Categoría: "))
    except ValueError as error:
        console.print(str(error), style="red")
        return presupuestos

    existente = buscar_presupuesto(presupuestos, periodo, categoria)

    if existente is not None:
        console.print("El presupuesto existe. Se actualizará.", style="yellow")
        limite = solicitar_monto(existente["limite_centavos"])
    else:
        console.print("Ingrese el límite mensual.")
        limite = solicitar_monto()

    actualizados = establecer_presupuesto(
        presupuestos, periodo, categoria, limite
    )

    if _guardar_cambio(actualizados):
        logger.info("Presupuesto creado o actualizado.")
        console.print("Presupuesto guardado correctamente.", style="green")
        return actualizados

    return presupuestos


def gestionar_baja(presupuestos: list, periodo: str) -> list:
    """
    Solicita la confirmación y elimina un presupuesto.

    Args:
        presupuestos (list): Presupuestos registrados.
        periodo (str): Mes seleccionado con formato AAAA-MM.

    Returns:
        list: Lista actualizada o lista original si se cancela o falla.
    """
    try:
        categoria = normalizar_categoria(input("Categoría a eliminar: "))
    except ValueError as error:
        console.print(str(error), style="red")
        return presupuestos

    actualizados = eliminar_presupuesto(presupuestos, periodo, categoria)

    if actualizados is None:
        console.print("No existe ese presupuesto en el mes.", style="red")
        return presupuestos

    if not confirmar_eliminacion():
        console.print("Operación cancelada.", style="yellow")
        return presupuestos

    if _guardar_cambio(actualizados):
        logger.info("Presupuesto eliminado.")
        console.print("Presupuesto eliminado correctamente.", style="green")
        return actualizados

    return presupuestos


def gestionar_presupuestos(movimientos: list) -> None:
    """
    Administra los presupuestos de un período mensual.

    Args:
        movimientos (list): Movimientos financieros registrados.
    """
    seleccion = solicitar_periodo()

    if seleccion is None:
        return

    anio, mes = seleccion
    periodo = f"{anio:04d}-{mes:02d}"

    try:
        presupuestos = cargar_presupuestos()
        resumen = calcular_resumen_mensual(movimientos, anio, mes)
    except (OSError, ValueError) as error:
        logger.error(
            "Error al consultar presupuestos: %s", type(error).__name__
        )
        console.print(
            f"Error al consultar presupuestos: {error}",
            style="red",
            markup=False,
        )
        return

    while True:
        mostrar_menu_presupuestos(periodo)
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "0":
            return
        elif opcion == "1":
            presupuestos = gestionar_alta(presupuestos, periodo)
        elif opcion == "2":
            resultados = calcular_control(presupuestos, resumen, periodo)
            mostrar_control_presupuestos(resultados, periodo)
        elif opcion == "3":
            resultados = calcular_control(presupuestos, resumen, periodo)
            mostrar_control_presupuestos(resultados, periodo)
            presupuestos = gestionar_baja(presupuestos, periodo)
        else:
            console.print("Opción inválida.", style="red")
