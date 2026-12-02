"""Módulo principal del gestor de finanzas personales MiFinanza."""

from archivo import cargar_movimientos, guardar_movimientos
from interfaz import (
    console,
    mostrar_menu,
    mostrar_movimientos,
    solicitar_monto,
)
from movimientos import registrar_movimiento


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
    try:
        main()

    except (KeyboardInterrupt, EOFError):
        console.print(
            "\nPrograma interrumpido por el usuario.",
            style="yellow",
        )