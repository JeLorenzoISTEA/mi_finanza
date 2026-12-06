"""Funciones para la interfaz de consola de MiFinanza."""

from datetime import date
from decimal import Decimal

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from objetivos import calcular_progreso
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
            "Gestor de Finanzas Personales\nVersión 1.0.1",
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
    Solicita confirmación antes de eliminar un registro.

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
        console.print("\nNo hay movimientos registrados.", style="yellow")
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


def mostrar_resumen_mensual(resumen: dict, anio: int, mes: int) -> None:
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
        "Ingresos totales", Text(formatear_monto(ingresos), style="green")
    )
    tabla.add_row(
        "Gastos totales", Text(formatear_monto(gastos), style="red")
    )
    tabla.add_row(
        "Saldo mensual", Text(formatear_monto(saldo), style=color_saldo)
    )
    tabla.add_row(
        "Porcentaje de ahorro", Text(texto_ahorro, style=color_saldo)
    )
    tabla.add_row(
        "Cantidad de movimientos", str(resumen["cantidad_movimientos"])
    )
    console.print(tabla)

    if resumen["cantidad_movimientos"] == 0:
        console.print(
            "No hay movimientos en el período seleccionado.", style="yellow"
        )

    gastos_por_categoria = resumen["gastos_por_categoria"]

    if not gastos_por_categoria:
        console.print(
            "No hay gastos registrados en este período.", style="yellow"
        )
        return

    tabla_categorias = Table(title="Gastos por categoría")
    tabla_categorias.add_column("Categoría")
    tabla_categorias.add_column("Total", justify="right")

    for categoria, monto in gastos_por_categoria.items():
        tabla_categorias.add_row(
            Text(categoria.capitalize()), formatear_monto(monto)
        )

    console.print(tabla_categorias)


def mostrar_menu_presupuestos(periodo: str) -> None:
    """
    Muestra las operaciones disponibles para un presupuesto mensual.

    Args:
        periodo (str): Mes seleccionado con formato AAAA-MM.
    """
    console.print(f"\nPRESUPUESTOS - {periodo}", style="cyan")
    console.print("1. Crear o actualizar presupuesto")
    console.print("2. Consultar control de presupuestos")
    console.print("3. Eliminar presupuesto")
    console.print("0. Volver al menú principal")


def mostrar_control_presupuestos(resultados: list, periodo: str) -> None:
    """
    Presenta los límites, gastos y alertas de un período.

    Args:
        resultados (list): Resultados del control por categoría.
        periodo (str): Mes seleccionado con formato AAAA-MM.
    """
    if not resultados:
        console.print(
            "No hay presupuestos ni gastos en este mes.", style="yellow"
        )
        return

    tabla = Table(title=f"Control de presupuestos - {periodo}")
    tabla.add_column("Categoría")
    tabla.add_column("Límite", justify="right")
    tabla.add_column("Gastado", justify="right")
    tabla.add_column("Disponible", justify="right")
    tabla.add_column("Uso", justify="right")
    tabla.add_column("Estado")

    colores = {
        "Disponible": "green",
        "Advertencia": "yellow",
        "Al límite": "yellow",
        "Excedido": "red",
        "Sin presupuesto": "dim",
    }

    for resultado in resultados:
        limite = resultado["limite_centavos"]
        disponible = resultado["disponible_centavos"]
        porcentaje = resultado["porcentaje"]
        estado = resultado["estado"]

        texto_limite = "-"
        texto_disponible = "-"
        texto_porcentaje = "-"

        if limite is not None:
            texto_limite = formatear_monto(limite)
            texto_disponible = formatear_monto(disponible)
            texto_porcentaje = f"{porcentaje:.2f}%".replace(".", ",")

        tabla.add_row(
            Text(resultado["categoria"].capitalize()),
            texto_limite,
            formatear_monto(resultado["gasto_centavos"]),
            texto_disponible,
            texto_porcentaje,
            Text(estado, style=colores[estado]),
        )

    console.print(tabla)


def mostrar_menu_objetivos() -> None:
    """Muestra las opciones del menú de objetivos de ahorro."""
    console.print("\nOBJETIVOS DE AHORRO", style="cyan")
    console.print("1. Crear objetivo")
    console.print("2. Consultar objetivos y progreso")
    console.print("3. Registrar aporte")
    console.print("4. Editar objetivo")
    console.print("5. Consultar historial de aportes")
    console.print("6. Eliminar objetivo")
    console.print("0. Volver al menú principal")


def mostrar_objetivos(objetivos: list) -> None:
    """
    Muestra las metas, los importes acumulados y el avance de cada objetivo.

    Args:
        objetivos (list): Objetivos de ahorro registrados.
    """
    if not objetivos:
        console.print("No hay objetivos registrados.", style="yellow")
        return

    tabla = Table(title="Objetivos de ahorro")
    tabla.add_column("ID")
    tabla.add_column("Objetivo")
    tabla.add_column("Meta", justify="right")
    tabla.add_column("Ahorrado", justify="right")
    tabla.add_column("Faltante", justify="right")
    tabla.add_column("Avance", justify="right")
    tabla.add_column("Estado")

    for objetivo in objetivos:
        progreso = calcular_progreso(objetivo)
        porcentaje = f"{progreso['porcentaje']:.2f}%".replace(".", ",")
        estado = progreso["estado"]
        color = "green" if estado == "Alcanzado" else "cyan"

        tabla.add_row(
            str(objetivo["id"]),
            Text(objetivo["nombre"]),
            formatear_monto(objetivo["meta_centavos"]),
            formatear_monto(progreso["ahorrado_centavos"]),
            formatear_monto(progreso["faltante_centavos"]),
            porcentaje,
            Text(estado, style=color),
        )

    console.print(tabla)


def mostrar_historial_aportes(objetivo: dict) -> None:
    """
    Presenta los aportes registrados para un objetivo específico.

    Args:
        objetivo (dict): Objetivo seleccionado.
    """
    console.print(Text(f"Historial de aportes: {objetivo['nombre']}"))

    if not objetivo["aportes"]:
        console.print("Todavía no hay aportes registrados.", style="yellow")
        return

    tabla = Table(title="Aportes registrados")
    tabla.add_column("N.º")
    tabla.add_column("Fecha")
    tabla.add_column("Importe", justify="right")

    for numero, aporte in enumerate(objetivo["aportes"], start=1):
        tabla.add_row(
            str(numero),
            aporte["fecha"],
            formatear_monto(aporte["monto_centavos"]),
        )

    console.print(tabla)
    progreso = calcular_progreso(objetivo)
    total = formatear_monto(progreso["ahorrado_centavos"])
    console.print(f"Total ahorrado: {total}", style="green")


def mostrar_menu_estadisticas() -> None:
    """Muestra las opciones para generar gráficos financieros."""
    console.print("\nESTADÍSTICAS FINANCIERAS", style="cyan")
    console.print("1. Gastos por categoría (mensual)")
    console.print("2. Comparación de ingresos y gastos (mensual)")
    console.print("3. Evolución financiera por mes (anual)")
    console.print("4. Progreso de los objetivos de ahorro")
    console.print("0. Volver al menú principal")


def solicitar_anio() -> int | None:
    """
    Solicita un año válido para consultar la evolución financiera.

    Returns:
        int | None: Año seleccionado o None si se cancela.
    """
    actual = date.today().year

    while True:
        entrada = input(
            f"Año AAAA [{actual:04d}] (0 para cancelar): "
        ).strip()

        if entrada == "0":
            return None
        if not entrada:
            return actual

        try:
            anio, _mes = convertir_periodo(entrada + "-01")
        except ValueError:
            console.print(
                "Ingrese un año válido de cuatro cifras.", style="red"
            )
        else:
            return anio


def mostrar_menu_reportes() -> None:
    """Muestre las opciones de exportación de reportes CSV."""
    console.print("\nEXPORTACIÓN DE REPORTES", style="cyan")
    console.print("1. Exportar movimientos mensuales")
    console.print("2. Exportar resumen financiero mensual")
    console.print("3. Exportar control de presupuestos")
    console.print("4. Exportar objetivos de ahorro")
    console.print("0. Volver al menú principal")
