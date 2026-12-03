"""Funciones para la interfaz de consola de MiFinanza."""

from decimal import Decimal

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from validaciones import convertir_monto

console = Console()


def mostrar_menu() -> None:
    """Muestra las opciones disponibles del menú principal."""
    console.print(
        Panel(
            "Gestor de Finanzas Personales\nVersión 0.5.0",
            title="MiFinanza",
            border_style="cyan",
        )
    )

    console.print("1. Registrar ingreso")
    console.print("2. Registrar gasto")
    console.print("3. Consultar movimientos")
    console.print("4. Editar movimiento")
    console.print("5. Eliminar movimiento")
    console.print("6. Administrar presupuestos")
    console.print("7. Administrar objetivos de ahorro")
    console.print("8. Consultar resumen mensual")
    console.print("9. Generar estadísticas")
    console.print("10. Exportar reporte")
    console.print("0. Salir")


def solicitar_monto(monto_actual: int | None = None) -> int:
    """
    Solicita un importe hasta que el usuario ingresa un valor válido.

    Args:
        monto_actual (int | None): Importe actual en centavos,
            si se está editando un movimiento.

    Returns:
        int: Importe expresado en centavos.
    """
    while True:
        if monto_actual is None:
            entrada = input("Ingrese el monto: $")
        else:
            entrada = input("Nuevo monto (Enter para conservar): $")

            if not entrada.strip():
                return monto_actual

        try:
            return convertir_monto(entrada)

        except ValueError as error:
            console.print(str(error), style="red")


def solicitar_id() -> int | None:
    """
    Solicita un identificador de movimiento válido.

    Returns:
        int | None: Identificador ingresado o None si se cancela.
    """
    while True:
        entrada = input("Ingrese el ID (Enter para cancelar): ").strip()

        if not entrada:
            return None

        try:
            id_movimiento = int(entrada)

            if id_movimiento > 0:
                return id_movimiento

            console.print("El ID debe ser positivo.", style="red")

        except ValueError:
            console.print("Ingrese un número entero.", style="red")


def mostrar_movimientos(movimientos: list) -> None:
    """
    Muestra los movimientos financieros en una tabla.

    Args:
        movimientos (list): Lista de movimientos registrados.
    """
    if not movimientos:
        console.print(
            "\nNo hay movimientos registrados.",
            style="yellow",
        )
        return

    tabla = Table(title="Movimientos financieros")

    tabla.add_column("ID")
    tabla.add_column("Fecha")
    tabla.add_column("Tipo")
    tabla.add_column("Descripción")
    tabla.add_column("Categoría")
    tabla.add_column("Monto", justify="right")

    for movimiento in movimientos:
        monto = Decimal(movimiento["monto_centavos"]) / 100

        tabla.add_row(
            str(movimiento["id"]),
            movimiento["fecha"],
            movimiento["tipo"],
            Text(movimiento["descripcion"]),
            Text(movimiento["categoria"]),
            f"${monto:.2f}".replace(".", ","),
        )

    console.print(tabla)