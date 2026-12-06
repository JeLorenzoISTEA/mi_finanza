# MiFinanza

Gestor de finanzas personales por consola desarrollado en Python.

**Versión:** 1.0.1

## Propósito

MiFinanza permite registrar ingresos y gastos, conocer el resultado financiero mensual, controlar presupuestos y seguir objetivos de ahorro. Está pensado para uso personal, local y sin conexión a servicios externos. Los datos se guardan en JSON y pueden exportarse en CSV o visualizarse mediante archivos en formato PNG.

## Requisitos e instalación

- Python 3.10 o superior (usar una versión compatible con las dependencias de `requirements.txt`).
- Git, si se desea clonar y mantener el repositorio.
- Windows con PowerShell para los comandos de este ejemplo.

Abrir una terminal en la raíz del proyecto. Si el entorno virtual todavía no existe, crearlo:

```powershell
python -m venv .venv
```

Instalar las dependencias:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ejecutar:

```powershell
.\.venv\Scripts\python.exe main.py
```

No es necesario activar el entorno virtual si se utiliza su intérprete directamente.

## Funcionalidades

| Opción | Funcionalidad |
|---|---|
| 1 | Registrar ingreso. |
| 2 | Registrar gasto. |
| 3 | Consultar movimientos. |
| 4 | Editar descripción, categoría e importe de un movimiento. |
| 5 | Eliminar movimientos previa confirmación. |
| 6 | Crear, consultar, actualizar y eliminar presupuestos mensuales por categoría. |
| 7 | Crear objetivos de ahorro, registrar aportes, consultar historial, editar y eliminar objetivos. |
| 8 | Consultar ingresos, gastos, saldo, porcentaje de ahorro y categorías por mes. |
| 9 | Generar gráficos de gastos, ingresos y gastos, evolución anual y objetivos. |
| 10 | Exportar movimientos, resumen mensual, presupuestos y objetivos a CSV. |
| 0 | Salir del programa. |

### Ejemplo de uso

1. Registrar un ingreso de `100000` con la opción 1.
2. Registrar un gasto de `30000` en la categoría Alimentación con la opción 2.
3. Consultar el período actual con la opción 8. Si son los únicos movimientos del período, el saldo es $70.000,00 y el porcentaje de ahorro es 70%.
4. Crear un presupuesto de Alimentación de `50000` con la opción 6. El consumo será 60% y el disponible $20.000,00.
5. Crear un objetivo con la opción 7 y registrar un aporte.
6. Generar un gráfico con la opción 9 o exportar el resumen mediante la opción 10.

Los importes se ingresan sin separador de miles, con punto o coma decimal. Los períodos se ingresan como `AAAA-MM`. Los importes se almacenan en centavos enteros; `Decimal` se utiliza para la conversión monetaria. Las categorías se comparan sin distinguir mayúsculas ni espacios sobrantes, pero conservan las diferencias de tildes.

### Control de presupuestos

- Disponible: consumo inferior al 80%.
- Advertencia: consumo desde el 80% hasta menos del 100%.
- Al límite: consumo del 100%.
- Excedido: consumo superior al 100%.
- Sin presupuesto: categoría con gastos pero sin límite asignado.

### Objetivos de ahorro

El progreso se calcula a partir de los aportes registrados. Los aportes se llevan por separado de los movimientos financieros: no se descuentan automáticamente del saldo mensual. Se permite superar una meta de ahorro.

## Organización del código

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Punto de entrada y coordinación de operaciones. |
| `interfaz.py` | Menús, solicitudes de datos y tablas con Rich. |
| `validaciones.py` | Validación y conversión de entradas. |
| `archivo.py` | Lectura, validación y escritura de JSON. |
| `movimientos.py` | Registro, búsqueda, edición y eliminación de movimientos. |
| `estadisticas.py` | Cálculos del resumen mensual. |
| `presupuestos.py` | Lógica del control de presupuestos. |
| `gestion_presupuestos.py` | Coordinación del menú de presupuestos. |
| `objetivos.py` | Metas, aportes y cálculo del progreso. |
| `gestion_objetivos.py` | Coordinación del menú de objetivos. |
| `analisis_datos.py` | Filtrado, agrupación y análisis con Pandas. |
| `graficos.py` | Generación de PNG con Matplotlib. |
| `gestion_estadisticas.py` | Coordinación del menú de gráficos. |
| `reportes.py` | Generación de CSV. |
| `gestion_reportes.py` | Coordinación del menú de reportes. |
| `registro.py` | Configuración de logging con rotación. |
| `tests/test_mifinanza.py` | Pruebas automatizadas. |
| `requirements.txt` | Dependencias instalables del proyecto. |
| `.gitignore` | Exclusión del entorno virtual y archivos locales. |

## Librerías Externas

- **Rich:** presentación de menús, paneles y tablas.
- **Pandas:** estructuras DataFrame, filtros, agrupaciones y sumas.
- **Matplotlib:** creación y exportación de gráficos PNG.

Las versiones instaladas se registran en `requirements.txt`.

### Biblioteca estándar

Se utilizan `json`, `csv`, `pathlib`, `datetime`, `decimal`, `logging` y `logging.handlers`. Para las pruebas también se utilizan `unittest`, `unittest.mock` y `tempfile`.

## Archivos generados y privacidad

Las carpetas se crean cuando el programa las necesita:

```text
datos/
    movimientos.json
    presupuestos.json
    objetivos.json
logs/
    mifinanza.log
reportes/
    csv/
    graficos/
```

Los JSON contienen los datos de la aplicación; los CSV y PNG contienen información derivada. Los logs registran eventos y errores, evitando incluir importes y descripciones. Los archivos de log rotan aproximadamente al llegar a 1 MB, con hasta tres copias históricas.

Estas carpetas y `.venv/` deben permanecer excluidas de Git. No se cifra la información local. Realizar copias de seguridad de `datos/` y mantener permisos adecuados sobre esa carpeta.

Para abrir los reportes desde Windows:

```powershell
explorer .\reportes
```

Para consultar los últimos eventos:

```powershell
Get-Content .\logs\mifinanza.log -Tail 20
```

## Manejo de errores

- Entradas inválidas: se informa el error y se solicita un valor correcto o se cancela la operación.
- Archivo inexistente: se inicia con una lista vacía.
- JSON incorrecto: se informa el error, sin sobrescribir el archivo automáticamente.
- Registros inválidos o ID duplicados: se rechaza la carga correspondiente.
- Error de escritura: las operaciones conservan la lista anterior. La escritura utiliza un archivo temporal antes de reemplazar el definitivo.
- Períodos sin ingresos: el porcentaje de ahorro no se calcula, evitando dividir por cero.
- Interrupción mediante Ctrl+C o fin de entrada: se finaliza de forma controlada.
- Imposibilidad inicial de crear el log: se informa y se permite continuar.

Ante un JSON inválido, conservar una copia antes de corregirlo. No eliminar datos para resolver un error sin contar con un respaldo.

## Pruebas automatizadas

Ejecutar desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas usan datos ficticios y directorios temporales. No modifican los JSON, reportes ni logs de uso personal. Comprueban validaciones, operaciones de movimientos, resumen mensual, presupuestos, objetivos, persistencia, errores de escritura, análisis con Pandas, exportación CSV, generación PNG, logging y conexión de las opciones del menú principal.

## Alcance y limitaciones

- Aplicación local por consola para una sola persona y una instancia a la vez.
- Una moneda: pesos argentinos (ARS).
- Los movimientos y aportes utilizan la fecha actual al registrarse. La edición de movimientos conserva la fecha y el tipo originales.
- El saldo mensual no equivale al saldo bancario.
- Los ID son únicos entre los registros existentes; pueden reutilizarse si se elimina el identificador más alto.
- Los presupuestos muestran alertas al consultarlos.
- Los objetivos no incluyen retiros ni correcciones individuales de aportes.
- Los reportes de un mismo período reemplazan los anteriores. La evolución anual representa meses sin movimientos con cero.
- No incluye autenticación, sincronización bancaria, cifrado ni acceso concurrente.