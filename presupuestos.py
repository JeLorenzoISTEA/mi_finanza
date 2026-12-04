"""Funciones para administrar y evaluar presupuestos mensuales."""

from decimal import Decimal

from validaciones import convertir_periodo, normalizar_categoria


def buscar_presupuesto(
    presupuestos: list, periodo: str, categoria: str
) -> dict | None:
    """
    Busca el presupuesto de una categoría y período.

    Args:
        presupuestos (list): Presupuestos registrados.
        periodo (str): Mes con formato AAAA-MM.
        categoria (str): Categoría que se desea buscar.

    Returns:
        dict | None: Presupuesto encontrado o None si no existe.

    Raises:
        ValueError: Si la categoría está vacía.
    """
    categoria = normalizar_categoria(categoria)

    for presupuesto in presupuestos:
        if (
            presupuesto["periodo"] == periodo
            and presupuesto["categoria"] == categoria
        ):
            return presupuesto

    return None


def establecer_presupuesto(
    presupuestos: list,
    periodo: str,
    categoria: str,
    limite_centavos: int,
) -> list:
    """
    Crea o actualiza un presupuesto mensual sin alterar la lista original.

    Args:
        presupuestos (list): Presupuestos registrados.
        periodo (str): Mes con formato AAAA-MM.
        categoria (str): Categoría del gasto.
        limite_centavos (int): Límite mensual expresado en centavos.

    Returns:
        list: Presupuestos con el nuevo límite incorporado.

    Raises:
        ValueError: Si el período, la categoría o el importe son inválidos.
    """
    anio, mes = convertir_periodo(periodo)
    periodo = f"{anio:04d}-{mes:02d}"
    categoria = normalizar_categoria(categoria)

    if type(limite_centavos) is not int or limite_centavos <= 0:
        raise ValueError("El límite debe ser un importe positivo.")

    nuevo = {
        "periodo": periodo,
        "categoria": categoria,
        "limite_centavos": limite_centavos,
    }

    copia = presupuestos.copy()
    existente = buscar_presupuesto(copia, periodo, categoria)

    if existente is not None:
        indice = copia.index(existente)
        copia[indice] = nuevo
    else:
        copia.append(nuevo)

    return copia


def eliminar_presupuesto(
    presupuestos: list, periodo: str, categoria: str
) -> list | None:
    """
    Elimina un presupuesto sin modificar la lista original.

    Args:
        presupuestos (list): Presupuestos registrados.
        periodo (str): Mes con formato AAAA-MM.
        categoria (str): Categoría del presupuesto.

    Returns:
        list | None: Nueva lista o None si el presupuesto no existe.

    Raises:
        ValueError: Si la categoría está vacía.
    """
    existente = buscar_presupuesto(presupuestos, periodo, categoria)

    if existente is None:
        return None

    copia = presupuestos.copy()
    copia.remove(existente)

    return copia


def evaluar_estado(gasto_centavos: int, limite_centavos: int) -> str:
    """
    Clasifica el consumo de un presupuesto.

    Args:
        gasto_centavos (int): Gasto acumulado en centavos.
        limite_centavos (int): Límite positivo en centavos.

    Returns:
        str: Disponible, Advertencia, Al límite o Excedido.
    """
    if gasto_centavos > limite_centavos:
        return "Excedido"
    if gasto_centavos == limite_centavos:
        return "Al límite"
    if gasto_centavos * 100 >= limite_centavos * 80:
        return "Advertencia"

    return "Disponible"


def calcular_control(
    presupuestos: list, resumen: dict, periodo: str
) -> list:
    """
    Compara los presupuestos mensuales contra los gastos reales.

    Args:
        presupuestos (list): Presupuestos registrados.
        resumen (dict): Resumen mensual del período consultado.
        periodo (str): Mes con formato AAAA-MM.

    Returns:
        list: Resultados de control por categoría.
    """
    gastos = resumen["gastos_por_categoria"]
    limites = {}

    for presupuesto in presupuestos:
        if presupuesto["periodo"] == periodo:
            limites[presupuesto["categoria"]] = presupuesto["limite_centavos"]

    categorias = list(limites)
    for categoria in gastos:
        if categoria not in categorias:
            categorias.append(categoria)

    resultados = []

    for categoria in sorted(categorias):
        gasto = gastos.get(categoria, 0)
        limite = limites.get(categoria)

        disponible = None
        porcentaje = None
        estado = "Sin presupuesto"

        if limite is not None:
            disponible = limite - gasto
            porcentaje = Decimal(gasto) * 100 / limite
            estado = evaluar_estado(gasto, limite)

        resultados.append({
            "categoria": categoria,
            "limite_centavos": limite,
            "gasto_centavos": gasto,
            "disponible_centavos": disponible,
            "porcentaje": porcentaje,
            "estado": estado,
        })

    return resultados
