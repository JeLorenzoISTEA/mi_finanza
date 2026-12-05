# MiFinanza

Gestor de finanzas personales desarrollado en Python.

## Objetivo

Administrar ingresos y gastos personales, controlar presupuestos y analizar la capacidad de ahorro mediante estadísticas y reportes.

## Requisitos

- Python 3
- Entorno virtual
- Dependencias incluidas en requirements.txt

## Instalación

`python -m venv .venv`

Activar el entorno virtual en Windows:

`.\.venv\Scripts\Activate.ps1`

Instalar las dependencias:

`python -m pip install -r requirements.txt`

## Ejecución

`python main.py`

## Librerías externas

- Rich: presentación de información por consola.

## Funcionalidades implementadas

- Registro de ingresos y gastos.
- Consulta de movimientos mediante tablas.
- Edición de movimientos existentes.
- Eliminación de movimientos previa confirmación.
- Generación de identificadores.
- Persistencia de datos mediante JSON.
- Validación de importes e identificadores.
- Manejo de errores de archivos.
- Interfaz de consola mediante Rich.
- Consulta del resumen financiero por mes y año.
- Cálculo de ingresos, gastos y saldo mensual.
- Cálculo del porcentaje de ahorro.
- Agrupación de gastos por categoría.
- Validación de períodos mensuales.
- Manejo de períodos sin movimientos o ingresos.
- Administración de presupuestos mensuales por categoría.
- Comparación de presupuestos contra gastos reales.
- Advertencias por consumo del presupuesto.
- Normalización de categorías.
- Persistencia independiente de presupuestos mediante JSON.
- Creación y administración de objetivos de ahorro.
- Registro de aportes individuales con fecha.
- Cálculo del progreso y del importe faltante.
- Historial de aportes por objetivo.
- Identificación de objetivos alcanzados.
- Persistencia independiente de objetivos mediante JSON.

## Estado del proyecto

Versión 0.8.0 - En desarrollo.

## Contexto académico

Proyecto de práctica para la materia Programación 1 de ISTEA, carrera Soporte de Infraestructuras.