"""Pruebas automatizadas de MiFinanza con datos ficticios y temporales."""

import csv
import logging
import unittest
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import analisis_datos
import archivo
import graficos
import main
import movimientos
import objetivos
import presupuestos
import registro
import reportes
from estadisticas import calcular_resumen_mensual
from validaciones import (
    convertir_id,
    convertir_monto,
    convertir_periodo,
    normalizar_categoria,
)


def datos_prueba() -> list:
    """Devuelve movimientos ficticios de dos períodos."""
    registros = [
        (1, "ingreso", "Sueldo", "Trabajo", 10000000, "2026-12-01"),
        (2, "gasto", "Comida", "Alimentación", 3000000, "2026-12-02"),
        (3, "gasto", "Verduras", " ALIMENTACIÓN ", 1000000, "2026-12-03"),
        (4, "gasto", "Internet", "Servicios", 500000, "2026-11-01"),
    ]
    campos = ["id", "tipo", "descripcion", "categoria", "monto_centavos",
              "fecha"]
    return [dict(zip(campos, valores)) for valores in registros]


class TestValidaciones(unittest.TestCase):
    """Comprueba las entradas de importes, ID, períodos y categorías."""

    def test_montos_validos(self) -> None:
        """Acepta coma decimal, punto decimal e importes enteros."""
        self.assertEqual(convertir_monto("12,50"), 1250)
        self.assertEqual(convertir_monto("12.50"), 1250)
        self.assertEqual(convertir_monto(" 42 "), 4200)

    def test_montos_invalidos(self) -> None:
        """Rechaza importes incorrectos sin convertirlos a cero."""
        for entrada in ("", "hola", "0", "-5", "NaN", "Infinity", "1.001",
                        "1000000000000"):
            with self.subTest(entrada=entrada):
                with self.assertRaises(ValueError):
                    convertir_monto(entrada)

    def test_identificadores(self) -> None:
        """Admite ID positivos y el cero de cancelación."""
        self.assertEqual(convertir_id("2"), 2)
        self.assertEqual(convertir_id("0"), 0)
        for entrada in ("-1", "1.5", "abc"):
            with self.assertRaises(ValueError):
                convertir_id(entrada)

    def test_periodos(self) -> None:
        """Rechaza meses inexistentes y formatos incorrectos."""
        self.assertEqual(convertir_periodo("2026-12"), (2026, 12))
        for entrada in ("2026-13", "2026-00", "2026-2", "hola"):
            with self.assertRaises(ValueError):
                convertir_periodo(entrada)

    def test_categorias(self) -> None:
        """Normaliza mayúsculas y espacios sin perder tildes."""
        self.assertEqual(normalizar_categoria(" COMIDA  RÁPIDA "),
                         "comida rápida")
        with self.assertRaises(ValueError):
            normalizar_categoria("   ")


class TestFinanzas(unittest.TestCase):
    """Comprueba la lógica financiera sin depender de la consola."""

    def test_movimientos(self) -> None:
        """Registra, busca, edita y elimina movimientos por ID."""
        datos = []
        for nombre in ("A", "B", "C"):
            movimientos.registrar_movimiento(datos, "gasto", nombre, "X", 100)
        copia = datos.copy()
        self.assertTrue(movimientos.editar_movimiento(copia, 2, "D", "X", 200))
        original = movimientos.buscar_movimiento(datos, 2)
        self.assertEqual(original["descripcion"], "B")
        self.assertEqual(copia[1]["fecha"], datos[1]["fecha"])
        self.assertTrue(movimientos.eliminar_movimiento(datos, 2))
        nuevo = movimientos.registrar_movimiento(datos, "gasto", "E", "X", 100)
        self.assertEqual(nuevo["id"], 4)
        self.assertIsNone(movimientos.buscar_movimiento(datos, 2))
        self.assertFalse(movimientos.eliminar_movimiento(datos, 99))
        self.assertFalse(
            movimientos.editar_movimiento(datos, 99, "F", "X", 100)
        )

    def test_resumen(self) -> None:
        """Calcula saldos, ahorro y categorías del mes seleccionado."""
        resumen = calcular_resumen_mensual(datos_prueba(), 2026, 12)
        self.assertEqual(resumen["ingresos_centavos"], 10000000)
        self.assertEqual(resumen["gastos_centavos"], 4000000)
        self.assertEqual(resumen["saldo_centavos"], 6000000)
        self.assertEqual(resumen["porcentaje_ahorro"], Decimal("60"))
        self.assertEqual(resumen["cantidad_movimientos"], 3)
        self.assertEqual(resumen["gastos_por_categoria"],
                         {"alimentación": 4000000})

    def test_resumen_sin_ingresos(self) -> None:
        """Evita la división por cero y contempla saldo negativo."""
        resumen = calcular_resumen_mensual(datos_prueba(), 2026, 11)
        self.assertEqual(resumen["saldo_centavos"], -500000)
        self.assertIsNone(resumen["porcentaje_ahorro"])
        vacio = calcular_resumen_mensual([], 2026, 12)
        self.assertEqual(vacio["cantidad_movimientos"], 0)

    def test_presupuesto(self) -> None:
        """Actualiza límites sin duplicar categorías normalizadas."""
        original = presupuestos.establecer_presupuesto([], "2026-12",
                                                       "Alimentación", 5000000)
        copia = presupuestos.establecer_presupuesto(original, "2026-12",
                                                    " ALIMENTACIÓN ", 3000000)
        self.assertEqual(len(copia), 1)
        self.assertEqual(original[0]["limite_centavos"], 5000000)
        resumen = calcular_resumen_mensual(datos_prueba(), 2026, 12)
        control = presupuestos.calcular_control(copia, resumen, "2026-12")
        self.assertEqual(control[0]["estado"], "Excedido")
        self.assertEqual(control[0]["disponible_centavos"], -1000000)
        self.assertEqual(presupuestos.eliminar_presupuesto(copia, "2026-12",
                                                          "Alimentación"), [])

    def test_alertas(self) -> None:
        """Comprueba los cuatro estados en sus límites exactos."""
        for gasto, estado in [(79, "Disponible"), (80, "Advertencia"),
                              (99, "Advertencia"), (100, "Al límite"),
                              (101, "Excedido")]:
            self.assertEqual(presupuestos.evaluar_estado(gasto, 100), estado)
        resumen = calcular_resumen_mensual(datos_prueba(), 2026, 12)
        control = presupuestos.calcular_control([], resumen, "2026-12")
        self.assertEqual(control[0]["estado"], "Sin presupuesto")

    def test_objetivos(self) -> None:
        """Acumula aportes sin modificar los registros originales."""
        original = objetivos.crear_objetivo([], "Notebook", 100000)
        actual = objetivos.registrar_aporte(original, 1, 25000)
        actual = objetivos.registrar_aporte(actual, 1, 80000)
        self.assertEqual(original[0]["aportes"], [])
        progreso = objetivos.calcular_progreso(actual[0])
        self.assertEqual(progreso["porcentaje"], Decimal("105"))
        self.assertEqual(progreso["faltante_centavos"], 0)
        self.assertEqual(progreso["estado"], "Alcanzado")
        editado = objetivos.editar_objetivo(actual, 1, "Notebook 2", 200000)
        self.assertEqual(len(editado[0]["aportes"]), 2)
        self.assertEqual(objetivos.eliminar_objetivo(editado, 1), [])
        with self.assertRaises(ValueError):
            objetivos.registrar_aporte(actual, 1, -1)

    def test_pandas(self) -> None:
        """Contrasta Pandas con el resumen financiero convencional."""
        datos = analisis_datos.crear_dataframe(datos_prueba())
        mes = analisis_datos.filtrar_periodo(datos, 2026, 12)
        totales = analisis_datos.totales_por_tipo(mes)
        categorias = analisis_datos.gastos_por_categoria(mes)
        resumen = calcular_resumen_mensual(datos_prueba(), 2026, 12)
        self.assertEqual(totales["ingreso"], resumen["ingresos_centavos"])
        self.assertEqual(categorias.to_dict(), resumen["gastos_por_categoria"])
        anual = analisis_datos.evolucion_anual(datos, 2026)
        self.assertEqual(len(anual), 12)
        self.assertEqual(anual.loc["Dic", "saldo"], 6000000)
        self.assertEqual(anual.loc["Ene", "saldo"], 0)


class TestArchivos(unittest.TestCase):
    """Prueba persistencia, reportes y logs en un directorio temporal."""

    def setUp(self) -> None:
        """Redirige todas las rutas para no tocar los datos reales."""
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.ruta = Path(temporal.name)
        rutas = [
            (archivo, "RUTA_ARCHIVO", self.ruta / "movimientos.json"),
            (archivo, "RUTA_PRESUPUESTOS", self.ruta / "presupuestos.json"),
            (archivo, "RUTA_OBJETIVOS", self.ruta / "objetivos.json"),
            (graficos, "RUTA_GRAFICOS", self.ruta / "graficos"),
            (reportes, "RUTA_REPORTES", self.ruta / "csv"),
            (registro, "RUTA_LOG", self.ruta / "logs" / "mifinanza.log"),
        ]
        for modulo, atributo, ruta in rutas:
            cambio = patch.object(modulo, atributo, ruta)
            cambio.start()
            self.addCleanup(cambio.stop)

    def test_persistencia(self) -> None:
        """Guarda y recupera las tres estructuras JSON."""
        self.assertEqual(archivo.cargar_movimientos(), [])
        datos = datos_prueba()
        limites = presupuestos.establecer_presupuesto([], "2026-12", "X", 100)
        metas = objetivos.crear_objetivo([], "Notebook", 100)
        archivo.guardar_movimientos(datos)
        archivo.guardar_presupuestos(limites)
        archivo.guardar_objetivos(metas)
        self.assertEqual(archivo.cargar_movimientos(), datos)
        self.assertEqual(archivo.cargar_presupuestos(), limites)
        self.assertEqual(archivo.cargar_objetivos(), metas)

    def test_json_danado(self) -> None:
        """Detecta JSON incorrecto sin sobrescribir el archivo."""
        archivo.RUTA_ARCHIVO.write_text("{invalido", encoding="utf-8")
        with self.assertRaises(ValueError):
            archivo.cargar_movimientos()
        self.assertEqual(archivo.RUTA_ARCHIVO.read_text(), "{invalido")

    def test_movimientos_invalidos(self) -> None:
        """Detecta errores de negocio en datos guardados."""
        for campo, valor in [("id", 0), ("tipo", "otro"),
                             ("monto_centavos", -1), ("fecha", "2026-02-30"),
                             ("descripcion", ""), ("categoria", " ")]:
            with self.subTest(campo=campo):
                datos = datos_prueba()
                datos[0][campo] = valor
                archivo.guardar_movimientos(datos)
                with self.assertRaises(ValueError):
                    archivo.cargar_movimientos()
        datos = datos_prueba()
        datos[1]["id"] = datos[0]["id"]
        archivo.guardar_movimientos(datos)
        with self.assertRaises(ValueError):
            archivo.cargar_movimientos()

    def test_error_guardado(self) -> None:
        """Conserva los datos originales ante un error de escritura."""
        datos = datos_prueba()
        archivo.guardar_movimientos(datos)
        anterior = archivo.RUTA_ARCHIVO.read_bytes()
        copia = datos.copy()
        copia.pop()
        with patch.object(Path, "replace", side_effect=PermissionError):
            with patch.object(main.console, "print"):
                with self.assertLogs(main.logger, level="ERROR"):
                    self.assertFalse(main.guardar_cambios(datos, copia))
        self.assertEqual(len(datos), 4)
        self.assertEqual(archivo.RUTA_ARCHIVO.read_bytes(), anterior)

    def test_csv(self) -> None:
        """Genera los cuatro reportes con valores y codificación correctos."""
        datos = datos_prueba()
        datos[1]["descripcion"] = "=1+1"
        limites = presupuestos.establecer_presupuesto([], "2026-12",
                                                      "Alimentación", 5000000)
        metas = objetivos.crear_objetivo([], "Notebook", 100000)
        archivo.guardar_movimientos(datos)
        anterior = archivo.RUTA_ARCHIVO.read_bytes()
        rutas = [reportes.exportar_movimientos(datos, 2026, 12),
                 reportes.exportar_resumen(datos, 2026, 12),
                 reportes.exportar_presupuestos(datos, limites, 2026, 12),
                 reportes.exportar_objetivos(metas)]
        for ruta in rutas:
            self.assertTrue(ruta.read_bytes().startswith(b"\xef\xbb\xbf"))
        with rutas[0].open(encoding="utf-8-sig", newline="") as documento:
            filas = list(csv.reader(documento, delimiter=";"))
        self.assertEqual(len(filas), 4)
        self.assertEqual(filas[1][-1], "100000,00")
        self.assertEqual(filas[2][3], "'=1+1")
        self.assertEqual(archivo.RUTA_ARCHIVO.read_bytes(), anterior)

    def test_graficos(self) -> None:
        """Comprueba que los cuatro gráficos se generan como PNG."""
        datos = analisis_datos.crear_dataframe(datos_prueba())
        mes = analisis_datos.filtrar_periodo(datos, 2026, 12)
        metas = objetivos.crear_objetivo([], "Notebook", 100000)
        rutas = [graficos.grafico_gastos(
            analisis_datos.gastos_por_categoria(mes), "2026-12"),
            graficos.grafico_ingresos_gastos(
                analisis_datos.totales_por_tipo(mes), "2026-12"),
            graficos.grafico_evolucion(
                analisis_datos.evolucion_anual(datos, 2026), 2026),
            graficos.grafico_objetivos(analisis_datos.datos_objetivos(metas))]
        for ruta in rutas:
            self.assertTrue(ruta.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    def test_logging(self) -> None:
        """Registra eventos en un log temporal y cierra los manejadores."""
        logger = logging.getLogger("mifinanza")
        anteriores = logger.handlers[:]
        nivel, propagar = logger.level, logger.propagate
        for handler in anteriores:
            logger.removeHandler(handler)
        try:
            registro.configurar_logging()
            logger.info("Evento de prueba.")
            self.assertIn("Evento de prueba.",
                          registro.RUTA_LOG.read_text(encoding="utf-8"))
        finally:
            for handler in logger.handlers[:]:
                logger.removeHandler(handler)
                handler.close()
            for handler in anteriores:
                logger.addHandler(handler)
            logger.setLevel(nivel)
            logger.propagate = propagar

    def test_menu_principal(self) -> None:
        """Verifica que las diez opciones se conectan a sus funciones."""
        acciones = {
            "cargar_movimiento": 2, "mostrar_movimientos": 1,
            "gestionar_edicion": 1, "gestionar_eliminacion": 1,
            "gestionar_presupuestos": 1, "gestionar_objetivos": 1,
            "gestionar_resumen": 1, "gestionar_estadisticas": 1,
            "gestionar_reportes": 1,
        }
        pruebas = {}
        for nombre in acciones:
            cambio = patch.object(main, nombre)
            pruebas[nombre] = cambio.start()
            self.addCleanup(cambio.stop)
        entradas = [valor for n in range(1, 11) for valor in (str(n), "")]
        with patch("builtins.input", side_effect=entradas + ["0"]):
            with patch.object(main.console, "print"):
                with patch.object(main.console, "clear"):
                    main.main()
        for nombre, cantidad in acciones.items():
            self.assertEqual(pruebas[nombre].call_count, cantidad)


if __name__ == "__main__":
    unittest.main()
