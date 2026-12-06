"""Módulo principal del gestor de finanzas personales MiFinanza."""

import logging

from archivo import cargar_movimientos, guardar_movimientos
from estadisticas import calcular_resumen_mensual
from gestion_estadisticas import gestionar_estadisticas
from gestion_objetivos import gestionar_objetivos
from gestion_presupuestos import gestionar_presupuestos
from gestion_reportes import gestionar_reportes
from interfaz import (
    confirmar_eliminacion,
    console,
    mostrar_menu,
    mostrar_movimientos,
    mostrar_resumen_mensual,
    solicitar_id,
    solicitar_monto,
    solicitar_periodo,
)
from movimientos import (
    buscar_movimiento,
    editar_movimiento,
    eliminar_movimiento,
    registrar_movimiento,
)
from registro import configurar_logging

logger = logging.getLogger("mifinanza." + __name__)


def guardar_cambios(
    movimientos: list,
    movimientos_actualizados: list,
) -> bool:
    """
    Guarda los cambios y actualiza la lista de movimientos.

    Args:
        movimientos (list): Lista original de movimientos.
        movimientos_actualizados (list): Lista con los cambios.

    Returns:
        bool: True si se guardaron los cambios, False si falló.
    """
    try:
        guardar_movimientos(movimientos_actualizados)
    except OSError as error:
        logger.error("Error al guardar movimientos: %s", type(error).__name__)
        console.print(
            f"No se pudieron guardar los cambios: {error}",
            style="red",
            markup=False,
        )
        return False

    movimientos[:] = movimientos_actualizados

    return True


def cargar_movimiento(movimientos: list, tipo: str) -> None:
    """
    Solicita los datos para registrar un movimiento.

    Args:
        movimientos (list): Lista de movimientos registrados.
        tipo (str): Tipo de movimiento, ingreso o gasto.
    """
    console.print(f"\nREGISTRAR {tipo.upper()}", style="cyan")

    descripcion = input("Descripción: ").strip()
    categoria = input("Categoría: ").strip()

    if not descripcion or not categoria:
        console.print(
            "La descripción y la categoría son obligatorias.",
            style="red",
        )
        return

    monto_centavos = solicitar_monto()
    copia = movimientos.copy()

    registrar_movimiento(
        copia, tipo, descripcion, categoria, monto_centavos
    )

    if guardar_cambios(movimientos, copia):
        logger.info("Movimiento registrado.")
        console.print("\nMovimiento registrado correctamente.", style="green")


def seleccionar_movimiento(movimientos: list) -> dict | None:
    """
    Permite seleccionar un movimiento mediante su ID.

    Args:
        movimientos (list): Lista de movimientos registrados.

    Returns:
        dict | None: Movimiento seleccionado o None.
    """
    mostrar_movimientos(movimientos)

    if not movimientos:
        return None

    id_movimiento = solicitar_id()

    if id_movimiento == 0:
        return None

    movimiento = buscar_movimiento(movimientos, id_movimiento)

    if movimiento is None:
        console.print("El movimiento no existe.", style="red")
        return None

    mostrar_movimientos([movimiento])

    return movimiento


def gestionar_edicion(movimientos: list) -> None:
    """
    Solicita y guarda los nuevos datos de un movimiento.

    Args:
        movimientos (list): Lista de movimientos registrados.
    """
    console.print("\nEDITAR MOVIMIENTO", style="cyan")
    movimiento = seleccionar_movimiento(movimientos)

    if movimiento is None:
        return

    console.print(
        "Presione Enter para conservar el valor actual.", style="yellow"
    )

    descripcion_actual = movimiento["descripcion"]
    categoria_actual = movimiento["categoria"]

    descripcion = input(f"Nueva descripción [{descripcion_actual}]: ").strip()
    categoria = input(f"Nueva categoría [{categoria_actual}]: ").strip()

    if not descripcion:
        descripcion = descripcion_actual

    if not categoria:
        categoria = categoria_actual

    monto_centavos = solicitar_monto(movimiento["monto_centavos"])
    copia = movimientos.copy()

    resultado = editar_movimiento(
        copia, movimiento["id"], descripcion, categoria, monto_centavos
    )

    if resultado and guardar_cambios(movimientos, copia):
        logger.info("Movimiento actualizado.")
        console.print("\nMovimiento actualizado correctamente.", style="green")


def gestionar_eliminacion(movimientos: list) -> None:
    """
    Solicita y confirma la eliminación de un movimiento.

    Args:
        movimientos (list): Lista de movimientos registrados.
    """
    console.print("\nELIMINAR MOVIMIENTO", style="cyan")
    movimiento = seleccionar_movimiento(movimientos)

    if movimiento is None:
        return

    if not confirmar_eliminacion():
        console.print("Operación cancelada.", style="yellow")
        return

    copia = movimientos.copy()
    resultado = eliminar_movimiento(copia, movimiento["id"])

    if resultado and guardar_cambios(movimientos, copia):
        logger.info("Movimiento eliminado.")
        console.print("\nMovimiento eliminado correctamente.", style="green")


def gestionar_resumen(movimientos: list) -> None:
    """
    Solicita un período y presenta su resumen financiero.

    Args:
        movimientos (list): Lista de movimientos registrados.
    """
    console.print("\nRESUMEN FINANCIERO MENSUAL", style="cyan")
    periodo = solicitar_periodo()

    if periodo is None:
        return

    anio, mes = periodo

    try:
        resumen = calcular_resumen_mensual(movimientos, anio, mes)
    except ValueError as error:
        logger.error("Error al calcular resumen: %s", type(error).__name__)
        console.print(
            f"Error al calcular el resumen: {error}", style="red", markup=False
        )
        return

    mostrar_resumen_mensual(resumen, anio, mes)
    logger.info("Resumen mensual consultado.")


def main() -> None:
    """Ejecuta el menú principal hasta que el usuario decide salir."""
    try:
        movimientos = cargar_movimientos()
    except (OSError, ValueError) as error:
        logger.error("Error al cargar movimientos: %s", type(error).__name__)
        console.print(
            f"Error al cargar los movimientos: {error}",
            style="red",
            markup=False,
        )
        return

    while True:
        mostrar_menu()
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "0":
            console.print("\n¡Hasta pronto!", style="green")
            break
        elif opcion == "1":
            cargar_movimiento(movimientos, "ingreso")
        elif opcion == "2":
            cargar_movimiento(movimientos, "gasto")
        elif opcion == "3":
            mostrar_movimientos(movimientos)
        elif opcion == "4":
            gestionar_edicion(movimientos)
        elif opcion == "5":
            gestionar_eliminacion(movimientos)
        elif opcion == "6":
            gestionar_presupuestos(movimientos)
        elif opcion == "7":
            gestionar_objetivos()
        elif opcion == "8":
            gestionar_resumen(movimientos)
        elif opcion == "9":
            gestionar_estadisticas(movimientos)
        elif opcion == "10":
            gestionar_reportes(movimientos)
        else:
            console.print("\nOpción inválida.", style="red")

        input("\nPresione Enter para continuar...")
        console.clear()


def ejecutar() -> None:
    """Configure el registro y ejecute el programa de forma controlada."""
    try:
        configurar_logging()
    except OSError:
        console.print(
            "No se pudo habilitar el archivo de log. El programa continuará.",
            style="yellow",
        )

    logger.info("Inicio del programa.")

    try:
        main()
    except (KeyboardInterrupt, EOFError):
        logger.warning("Programa interrumpido por el usuario.")
        console.print(
            "\nPrograma interrumpido por el usuario.", style="yellow"
        )
    except Exception as error:
        logger.error("Error inesperado: %s", type(error).__name__)
        raise
    finally:
        logger.info("Fin del programa.")


if __name__ == "__main__":
    ejecutar()
