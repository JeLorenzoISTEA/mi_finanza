"""Módulo principal del gestor de finanzas personales MiFinanza."""

from rich.console import Console
from rich.panel import Panel

console = Console()


def mostrar_menu() -> None:
    """Muestra las opciones disponibles del menú principal."""
    console.print(
        Panel(
            "Gestor de Finanzas Personales\nVersión 0.1.0",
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


def main() -> None:
    """Ejecuta el menú principal hasta que el usuario decide salir."""
    while True:
        mostrar_menu()

        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "0":
            console.print("\n¡Hasta pronto!", style="green")
            break

        elif opcion in (
            "1", "2", "3", "4", "5",
            "6", "7", "8", "9", "10"
        ):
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