"""Coordina las operaciones de objetivos de ahorro desde el menú."""

import logging

from archivo import cargar_objetivos, guardar_objetivos
from interfaz import (
    confirmar_eliminacion,
    console,
    mostrar_historial_aportes,
    mostrar_menu_objetivos,
    mostrar_objetivos,
    solicitar_id,
    solicitar_monto,
)
from objetivos import (
    buscar_objetivo,
    crear_objetivo,
    editar_objetivo,
    eliminar_objetivo,
    registrar_aporte,
)


logger = logging.getLogger("mifinanza." + __name__)


def _guardar_cambio(
    originales: list, actualizados: list, operacion: str
) -> list:
    """
    Guarda los cambios o conserva los objetivos originales si falla.

    Args:
        originales (list): Objetivos antes de la modificación.
        actualizados (list): Objetivos con los cambios aplicados.
        operacion (str): Operación realizada, sin datos personales.

    Returns:
        list: Objetivos que permanecen guardados.
    """
    try:
        guardar_objetivos(actualizados)
    except OSError as error:
        logger.error("Error al guardar objetivos: %s", type(error).__name__)
        console.print(
            f"No se pudieron guardar los objetivos: {error}",
            style="red",
            markup=False,
        )
        return originales

    logger.info("%s", operacion)
    console.print("Cambios guardados correctamente.", style="green")
    return actualizados


def seleccionar_objetivo(objetivos: list) -> dict | None:
    """
    Permite seleccionar un objetivo de ahorro mediante su ID.

    Args:
        objetivos (list): Objetivos registrados.

    Returns:
        dict | None: Objetivo seleccionado o None si se cancela o no existe.
    """
    mostrar_objetivos(objetivos)

    if not objetivos:
        return None

    id_objetivo = solicitar_id()

    if id_objetivo == 0:
        return None

    objetivo = buscar_objetivo(objetivos, id_objetivo)

    if objetivo is None:
        console.print("El objetivo no existe.", style="red")

    return objetivo


def gestionar_alta(objetivos: list) -> list:
    """
    Solicita los datos de un nuevo objetivo y lo guarda.

    Args:
        objetivos (list): Objetivos registrados.

    Returns:
        list: Objetivos guardados después de la operación.
    """
    nombre = input("Nombre del objetivo: ").strip()

    if not nombre:
        console.print("El nombre es obligatorio.", style="red")
        return objetivos

    console.print("Ingrese el importe total de la meta.")
    meta = solicitar_monto()
    actualizados = crear_objetivo(objetivos, nombre, meta)

    return _guardar_cambio(objetivos, actualizados, "Objetivo creado.")


def gestionar_aporte(objetivos: list) -> list:
    """
    Solicita y registra un aporte en el objetivo seleccionado.

    Args:
        objetivos (list): Objetivos registrados.

    Returns:
        list: Objetivos guardados después de la operación.
    """
    objetivo = seleccionar_objetivo(objetivos)

    if objetivo is None:
        return objetivos

    console.print("Ingrese el importe que ya destinó al ahorro.")
    monto = solicitar_monto()
    actualizados = registrar_aporte(objetivos, objetivo["id"], monto)

    if actualizados is None:
        return objetivos

    return _guardar_cambio(objetivos, actualizados, "Aporte registrado.")


def gestionar_edicion(objetivos: list) -> list:
    """
    Solicita y guarda el nuevo nombre y la meta del objetivo.

    Args:
        objetivos (list): Objetivos registrados.

    Returns:
        list: Objetivos guardados después de la operación.
    """
    objetivo = seleccionar_objetivo(objetivos)

    if objetivo is None:
        return objetivos

    console.print("Presione Enter para conservar el valor actual.")
    nombre = input(f"Nuevo nombre [{objetivo['nombre']}]: ").strip()

    if not nombre:
        nombre = objetivo["nombre"]

    meta = solicitar_monto(objetivo["meta_centavos"])
    actualizados = editar_objetivo(
        objetivos, objetivo["id"], nombre, meta
    )

    if actualizados is None:
        return objetivos

    return _guardar_cambio(objetivos, actualizados, "Objetivo actualizado.")


def gestionar_baja(objetivos: list) -> list:
    """
    Elimina un objetivo previa confirmación.

    Args:
        objetivos (list): Objetivos registrados.

    Returns:
        list: Objetivos guardados después de la operación.
    """
    objetivo = seleccionar_objetivo(objetivos)

    if objetivo is None:
        return objetivos

    console.print(
        "Se eliminará el objetivo y su historial de aportes.",
        style="yellow",
    )

    if not confirmar_eliminacion():
        console.print("Operación cancelada.", style="yellow")
        return objetivos

    actualizados = eliminar_objetivo(objetivos, objetivo["id"])

    if actualizados is None:
        return objetivos

    return _guardar_cambio(objetivos, actualizados, "Objetivo eliminado.")


def gestionar_objetivos() -> None:
    """Ejecuta el submenú de administración de objetivos de ahorro."""
    try:
        objetivos = cargar_objetivos()
    except (OSError, ValueError) as error:
        logger.error("Error al cargar objetivos: %s", type(error).__name__)
        console.print(
            f"Error al cargar los objetivos: {error}",
            style="red",
            markup=False,
        )
        return

    while True:
        mostrar_menu_objetivos()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "0":
            return
        elif opcion == "1":
            objetivos = gestionar_alta(objetivos)
        elif opcion == "2":
            mostrar_objetivos(objetivos)
        elif opcion == "3":
            objetivos = gestionar_aporte(objetivos)
        elif opcion == "4":
            objetivos = gestionar_edicion(objetivos)
        elif opcion == "5":
            objetivo = seleccionar_objetivo(objetivos)
            if objetivo is not None:
                mostrar_historial_aportes(objetivo)
        elif opcion == "6":
            objetivos = gestionar_baja(objetivos)
        else:
            console.print("Opción inválida.", style="red")
