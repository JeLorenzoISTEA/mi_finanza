"""Funciones para la interfaz de consola de MiFinanza."""

from datetime import date
from decimal import Decimal

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from validaciones import (
    convertir_id,
    convertir_monto,
    convertir_periodo,
)

console = Console()


def mostrar_menu() -> None:
    """Muestra las opciones disponibles del menú principal."""
    console.print(
        Panel(
            "Gestor de Finanzas Personales\nVersión 0.6.0",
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


def formatear_monto(monto_centavos: int) -> str:
    """
    Convierte un importe en centavos a formato monetario.

    Args:
        monto_centavos (int): Importe expresado en centavos.

    Returns:
        str: Importe con símbolo monetario y decimales.
    """
    monto = Decimal(monto_centavos) / 100

    return f"${monto:,.2f}".replace(",", "X").replace(
        ".", ","
    ).replace("X", ".")


def solicitar_monto(monto_actual: int | None = None) -> int:
    """
    Solicita un importe monetario válido.

    Args:
        monto_actual (int | None): Importe original al editar.

    Returns:
        int: Importe expresado en centavos.
    """
    mensaje = "Ingrese el monto: $"

    if monto_actual is not None:
        mensaje = f"Nuevo monto [{formatear_monto(monto_actual)}]: "

    while True:
        entrada = input(mensaje).strip()

        if not entrada and monto_actual is not None:
            return monto_actual

        try:
            return convertir_monto(entrada)

        except ValueError as error:
            console.print(str(error), style="red")


def solicitar_id() -> int:
    """
    Solicita un identificador válido.

    Returns:
        int: Identificador ingresado o cero para cancelar.
    """
    while True:
        entrada = input("Ingrese el ID (0 para cancelar): ")

        try:
            return convertir_id(entrada)

        except ValueError as error:
            console.print(str(error), style="red")


def solicitar_periodo() -> tuple[int, int] | None:
    """
    Solicita el año y mes que se desea consultar.

    Returns:
        tuple | None: Año y mes, o None si se cancela.
    """
    periodo_actual = date.today().isoformat()[:7]

    while True:
        entrada = input(
            f"Período AAAA-MM [{periodo_actual}] (0 para cancelar): "
        ).strip()

        if entrada == "0":
            return None

        if not entrada:
            entrada = periodo_actual

        try:
            return convertir_periodo(entrada)

        except ValueError as error:
            console.print(str(error), style="red")


def confirmar_eliminacion() -> bool:
    """
    Solicita confirmación antes de eliminar un movimiento.

    Returns:
        bool: True si confirma, False si cancela.
    """
    while True:
        respuesta = input(
            "¿Confirma la eliminación? (s/N): "
        ).strip().lower()

        if respuesta == "s":
            return True

        if respuesta in ("n", ""):
            return False

        console.print("Ingrese s o n.", style="red")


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
        tabla.add_row(
            str(movimiento["id"]),
            movimiento["fecha"],
            movimiento["tipo"],
            Text(movimiento["descripcion"]),
            Text(movimiento["categoria"]),
            formatear_monto(movimiento["monto_centavos"]),
        )

    console.print(tabla)


def mostrar_resumen_mensual(
    resumen: dict,
    anio: int,
    mes: int,
) -> None:
    """
    Muestra los resultados financieros de un período.

    Args:
        resumen (dict): Resultados de los cálculos financieros.
        anio (int): Año consultado.
        mes (int): Mes consultado.
    """
    tabla = Table(title=f"Resumen financiero - {anio:04d}-{mes:02d}")

    tabla.add_column("Concepto")
    tabla.add_column("Resultado", justify="right")

    ingresos = resumen["ingresos_centavos"]
    gastos = resumen["gastos_centavos"]
    saldo = resumen["saldo_centavos"]
    porcentaje = resumen["porcentaje_ahorro"]

    color_saldo = "green" if saldo >= 0 else "red"

    if porcentaje is None:
        texto_ahorro = "No disponible"
    else:
        texto_ahorro = f"{porcentaje:.2f}%".replace(".", ",")

    tabla.add_row(
        "Ingresos totales",
        Text(formatear_monto(ingresos), style="green"),
    )
    tabla.add_row(
        "Gastos totales",
        Text(formatear_monto(gastos), style="red"),
    )
    tabla.add_row(
        "Saldo mensual",
        Text(formatear_monto(saldo), style=color_saldo),
    )
    tabla.add_row(
        "Porcentaje de ahorro",
        Text(texto_ahorro, style=color_saldo),
    )
    tabla.add_row(
        "Cantidad de movimientos",
        str(resumen["cantidad_movimientos"]),
    )

    console.print(tabla)

    if resumen["cantidad_movimientos"] == 0:
        console.print(
            "No hay movimientos en el período seleccionado.",
            style="yellow",
        )

    gastos_por_categoria = resumen["gastos_por_categoria"]

    if not gastos_por_categoria:
        console.print(
            "No hay gastos registrados en este período.",
            style="yellow",
        )
        return

    tabla_categorias = Table(title="Gastos por categoría")

    tabla_categorias.add_column("Categoría")
    tabla_categorias.add_column("Total", justify="right")

    for categoria, monto in gastos_por_categoria.items():
        tabla_categorias.add_row(
            Text(categoria),
            formatear_monto(monto),
        )

    console.print(tabla_categorias)