"""Módulo principal del gestor de finanzas personales MiFinanza."""

from archivo import cargar_movimientos, guardar_movimientos
from interfaz import (
    console,
    mostrar_menu,
    mostrar_movimientos,
    solicitar_id,
    solicitar_monto,
)
from movimientos import (
    buscar_movimiento,
    editar_movimiento,
    eliminar_movimiento,
    registrar_movimiento,
)


def guardar_cambios(
    movimientos: list,
    movimientos_actualizados: list,
) -> bool:
    """
    Guarda los cambios y actualiza la lista de movimientos.

    Args:
        movimientos (list): Lista original de movimientos.
        movimientos_actualizados (list): Lista con las modificaciones.

    Returns:
        bool: True si se guardaron los cambios, False si hubo un error.
    """
    try:
        guardar_movimientos(movimientos_actualizados)

    except OSError as error:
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

    movimientos_actualizados = movimientos.copy()

    registrar_movimiento(
        movimientos_actualizados,
        tipo,
        descripcion,
        categoria,
        monto_centavos,
    )

    if guardar_cambios(movimientos, movimientos_actualizados):
        console.print(
            "\nMovimiento registrado correctamente.",
            style="green",
        )


def modificar_movimiento(movimientos: list) -> None:
    """
    Solicita los datos para editar un movimiento existente.

    Args:
        movimientos (list): Lista de movimientos registrados.
    """
    console.print("\nEDITAR MOVIMIENTO", style="cyan")

    if not movimientos:
        mostrar_movimientos(movimientos)
        return

    mostrar_movimientos(movimientos)

    id_movimiento = solicitar_id()

    if id_movimiento is None:
        return

    movimiento = buscar_movimiento(movimientos, id_movimiento)

    if movimiento is None:
        console.print("Movimiento no encontrado.", style="red")
        return

    console.print("\nDatos actuales:", style="cyan")
    mostrar_movimientos([movimiento])

    console.print(
        "\nPresione Enter para conservar un dato.",
        style="yellow",
    )

    descripcion = input("Nueva descripción: ").strip()
    categoria = input("Nueva categoría: ").strip()

    if not descripcion:
        descripcion = movimiento["descripcion"]

    if not categoria:
        categoria = movimiento["categoria"]

    monto_centavos = solicitar_monto(movimiento["monto_centavos"])

    movimientos_actualizados = movimientos.copy()

    editar_movimiento(
        movimientos_actualizados,
        id_movimiento,
        descripcion,
        categoria,
        monto_centavos,
    )

    if guardar_cambios(movimientos, movimientos_actualizados):
        console.print(
            "\nMovimiento editado correctamente.",
            style="green",
        )


def borrar_movimiento(movimientos: list) -> None:
    """
    Solicita confirmación y elimina un movimiento existente.

    Args:
        movimientos (list): Lista de movimientos registrados.
    """
    console.print("\nELIMINAR MOVIMIENTO", style="cyan")

    if not movimientos:
        mostrar_movimientos(movimientos)
        return

    mostrar_movimientos(movimientos)

    id_movimiento = solicitar_id()

    if id_movimiento is None:
        return

    movimiento = buscar_movimiento(movimientos, id_movimiento)

    if movimiento is None:
        console.print("Movimiento no encontrado.", style="red")
        return

    mostrar_movimientos([movimiento])

    confirmacion = input(
        "\n¿Confirma la eliminación? (S/N): "
    ).strip().lower()

    if confirmacion not in ("s", "si", "sí"):
        console.print("Operación cancelada.", style="yellow")
        return

    movimientos_actualizados = movimientos.copy()

    eliminar_movimiento(
        movimientos_actualizados,
        id_movimiento,
    )

    if guardar_cambios(movimientos, movimientos_actualizados):
        console.print(
            "\nMovimiento eliminado correctamente.",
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

        elif opcion == "4":
            modificar_movimiento(movimientos)

        elif opcion == "5":
            borrar_movimiento(movimientos)

        elif opcion in ("6", "7", "8", "9", "10"):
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