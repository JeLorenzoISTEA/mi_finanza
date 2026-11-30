"""Módulo principal del gestor de finanzas personales MiFinanza."""

from decimal import Decimal, InvalidOperation

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from archivo import cargar_movimientos, guardar_movimientos
from movimientos import registrar_movimiento

console = Console()


def mostrar_menu() -> None:
    """Muestra las opciones disponibles del menú principal."""
    console.print(
        Panel(
            "Gestor de Finanzas Personales\nVersión 0.3.0",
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


def solicitar_monto() -> int:
    """
    Solicita y valida un importe monetario.

    Returns:
        int: Importe expresado en centavos.
    """
    while True:
        entrada = input("Ingrese el monto: $").strip()

        try:
            monto = Decimal(entrada.replace(",", "."))

            if not monto.is_finite() or monto <= 0:
                console.print(
                    "El monto debe ser positivo y finito.",
                    style="red",
                )

            elif monto > Decimal("999999999999.99"):
                console.print(
                    "El monto es demasiado grande.",
                    style="red",
                )

            elif monto != monto.quantize(Decimal("0.01")):
                console.print(
                    "Ingrese como máximo dos decimales.",
                    style="red",
                )

            else:
                return int(monto * 100)

        except InvalidOperation:
            console.print(
                "Ingrese un monto numérico.",
                style="red",
            )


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

    registrar_movimiento(
        movimientos,
        tipo,
        descripcion,
        categoria,
        monto_centavos,
    )

    try:
        guardar_movimientos(movimientos)

    except OSError as error:
        movimientos.pop()

        console.print(
            f"No se pudo guardar el movimiento: {error}",
            style="red",
            markup=False,
        )
        return

    console.print(
        "\nMovimiento registrado correctamente.",
        style="green",
    )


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


def main() -> None:
    """Ejecuta el menú principal hasta que el usuario decide salir."""
    try:
        movimientos = cargar_movimientos()

    except (OSError, ValueError) as error:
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

        elif opcion in ("4", "5", "6", "7", "8", "9", "10"):
            console.print(
                "\nFuncionalidad pendiente de implementación.",
                style="yellow",
            )

        else:
            console.print("\nOpción inválida.", style="red")

        input("\nPresione Enter para continuar...")
        console.clear()


if __name__ == "__main__":
    main()