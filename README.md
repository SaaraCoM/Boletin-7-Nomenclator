# Boletín 7

## 1. Objetivo del proyecto
Este proyecto implementa una aplicación de escritorio para analizar nombres de pila por décadas en España.

La aplicación:
- lee un Excel histórico
- transforma las filas en objetos del dominio
- ejecuta consultas analíticas sobre esos objetos
- representa resultados en tablas y gráficos
- permite exportar una vista matricial del nomenclátor a Excel

El flujo general es:

```text
Excel -> factoria -> objetos del dominio -> consultas -> interfaz PySide6 -> tablas / gráficos / exportación
```

## 2. Estructura actual del proyecto

```text
Boletin 7/
├── data/
│   └── frecuencia_nombres.xlsx
├── exports/
├── src/
│   ├── main.py
│   ├── factoria.py
│   ├── nombre.py
│   ├── nomenclator.py
│   ├── registro_periodo.py
│   └── app/
│       ├── __init__.py
│       ├── main_window.py
│       ├── interfaz.py
│       ├── componentes.py
│       ├── dialogos.py
│       ├── estilos.py
│       ├── vistas.py
│       └── assets/
│           └── nomenclator_logo.svg
└── README.md
```

## 3. Responsabilidades POO

### `RegistroPeriodo`
Representa un dato elemental del histórico.

Cada objeto almacena:
- `periodo`
- `frecuencia`
- `tanto_por_mil`

### `Nombre`
Representa un nombre concreto de un género concreto.

Cada objeto almacena:
- el texto del nombre
- el género
- un diccionario de registros históricos indexado por década

Idea interna:

```text
nombre.registros = {
    "1930 a 1939": RegistroPeriodo(...),
    "1940 a 1949": RegistroPeriodo(...),
    ...
}
```

### `Nomenclator`
Es el agregado principal del dominio.

Responsabilidades:
- almacenar todos los nombres
- añadir registros
- filtrar por género o década
- ordenar resultados
- resolver las consultas del boletín
- exportar a Excel

Idea interna:

```text
self.nombres = {
    ("MARIA", "Mujer"): Nombre(...),
    ("ANTONIO", "Hombre"): Nombre(...),
    ...
}
```

### `ExcelNomenclatorParser` en `factoria.py`
Responsabilidad:
- leer el Excel real
- detectar bloques por décadas
- normalizar datos
- construir un `Nomenclator`

### `NameAnalyticsService` en `src/app/main_window.py`
Es el servicio de consultas de la aplicación PySide6 actual.

Responsabilidades:
- mantener el dataset activo de la interfaz
- transformar el modelo en filas listas para tabla
- producir series para gráficos
- exportar la matriz tipo Excel que se ve en la vista `Data`

### `MainWindow`
Coordina:
- carga de datos
- tema
- navegación
- header global
- vistas
- estado de la aplicación

## 4. Flujo de ejecución

### Paso 1. Arranque
Se ejecuta:

```bash
python src/main.py
```

Pseudocódigo:

```text
crear QApplication
aplicar QSS
crear MainWindow
mostrar ventana
esperar eventos
```

### Paso 2. Carga de datos
`MainWindow` crea un `DataProvider`.

Pseudocódigo:

```text
si existe data/frecuencia_nombres.xlsx:
    intentar leer Excel real
    si funciona:
        usar datos reales
    si falla:
        usar dataset simulado
si no existe:
    usar dataset simulado
```

### Paso 3. Transformación a objetos
La factoria convierte filas Excel en objetos:

```text
fila Excel
-> nombre
-> género
-> década
-> frecuencia
-> tanto por mil
-> RegistroPeriodo
-> Nombre
-> Nomenclator
```

### Paso 4. Construcción de la interfaz
La ventana principal crea:
- `Sidebar`
- `HeaderBar`
- `QStackedWidget`
- vistas de la aplicación

Orden actual de vistas:
1. `Data`
2. `Tops y filtros`
3. `Simples / compuestos`
4. `Longitud media`
5. `Patrones`
6. `Tendencias y diversificación`

La aplicación arranca directamente en `Data`.

### Paso 5. Ejecución de consultas
Cuando el usuario interactúa con la app:

```text
leer controles
validar entradas
construir lista filtrada o parámetros
invocar método del servicio o del dominio
recibir lista / diccionario / serie
actualizar tabla
actualizar gráfico
actualizar estado
```

## 5. Correspondencia entre tareas y código

## 5.1 Tareas del dominio en `src/nomenclator.py`

### 1. Exportación a Excel en formato nomenclátor
Método principal:
- [exportar_excel](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:553>)

Métodos auxiliares:
- [cabecera_matriz_nomenclator](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:534>)
- [filas_matriz_nomenclator](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:540>)

### 2. Nombre con mayor frecuencia absoluta
- [nombre_mas_frecuente](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:96>)

### 3. Top N histórico
- [top_n_nombres](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:104>)

### 4. Acumulado por inicial y década
- [acumulados_por_inicial_y_periodo](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:110>)

### 5. Letra más frecuente y porcentaje por década
- [inicial_mas_frecuente_y_porcentaje_por_periodo](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:140>)

Método compatible con vistas antiguas:
- [letra_mas_frecuente_por_periodo](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:159>)

### 6. Porcentaje de simples y compuestos
- [porcentajes_simples_compuestos_por_periodo](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:218>)

Base de cálculo:
- [evolucion_simples_compuestos](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:192>)

### 7. Longitud media por década
- [longitud_media_por_periodo](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:239>)

### 8. Nombres presentes al menos N décadas
- [presentes_al_menos_n_periodos](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:265>)

### 9. Moda temprana y olvido posterior
- [de_moda_al_principio](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:274>)

### 10. Moda reciente
- [de_moda_al_final](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:300>)

### 11. Resurgimiento
- [resurgen](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:325>)

### 12. Tendencia gráfica de nombres
- [graficar_tendencia](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:366>)

### 13. Mayor incremento absoluto del tanto por mil
- [mayores_incrementos_tanto_por_mil](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:438>)

Método base reutilizable:
- [mayores_incrementos](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:403>)

### 14. Diversificación
- [concentracion_top_n](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:442>)

### 15. Representación gráfica de la diversificación
- [graficar_concentracion](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/nomenclator.py:473>)

## 5.2 Tareas activas de la interfaz PySide6 en `src/app/main_window.py`

### Vista `Data`
Responsabilidad:
- mostrar la matriz del nomenclátor
- exportar el Excel visible

Métodos principales:
- [DataView](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:2268>)
- [nomenclator_matrix_rows](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:870>)
- [export_nomenclator_matrix_excel](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:883>)

### Vista `Tops y filtros`
- top histórico: [top_historical](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:622>)
- consulta por inicial y década: [names_by_initial_and_decade](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:635>)

### Vista `Simples / compuestos`
- serie temporal: [simple_compound_evolution](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:658>)
- reparto por década: [simple_compound_summary_for_decade](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:697>)

### Vista `Longitud media`
- longitud media por década: [average_length_by_decade](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:712>)

### Vista `Patrones`
- persistencia: [names_at_least_n_decades](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:761>)
- moda temprana: [early_fashion_then_forgotten](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:771>)
- moda reciente: [recent_fashion](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:784>)
- resurgimiento: [resurgence](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:797>)

### Vista `Tendencias y diversificación`
- tendencias: [trend_series](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:807>)
- incrementos: [top_absolute_per_mille_increase](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:824>)
- diversificación: [diversification_top_n](</c:/Users/Sara/OneDrive - UNIVERSIDAD DE SEVILLA/Escritorio/Codigos/2 Cuatrimestre/Clases/Boletin 7/src/app/main_window.py:850>)

## 6. Pseudocódigo de las tareas

## 6.1 Tarea 1
Escriba en un Excel la información de Nomenclator con una fila para cada nombre, y columnas con el género y los valores correspondientes a cada década.

```text
crear libro Excel
crear hoja "Nomenclator"

cabecera = ["Nombre", "Género"]
para cada década:
    añadir década a cabecera

escribir cabecera

para cada nombre del nomenclator:
    fila = [nombre, género]

    para cada década:
        registro = buscar nombre.registros[década]
        si existe:
            añadir frecuencia a fila
        si no existe:
            añadir 0 a fila

    escribir fila

guardar libro
```

## 6.2 Tarea 2
Dado un genero que puede ser None, devuelva cuál es el nombre de ese género con mayor frecuencia absoluta en todas las décadas.

```text
crear lista filtrada por género
ordenar la lista por frecuencia acumulada descendente
devolver el primer elemento
```

## 6.3 Tarea 3
Dado un género que puede ser None, ¿Cuáles son los n nombres más usados (frecuencia absoluta) en todo el histórico para ese género?

```text
crear lista filtrada por género
ordenar por frecuencia acumulada descendente
tomar los primeros n con slicing
devolver lista
```

## 6.4 Tarea 4
Dado un género que puede ser None devuelve un diccionario en el que asocia a cada inicial de nombre una lista con tuplas de valores que acumule para cada década la frecuencia absoluta de los nombres que empiezan por esa inicial.

```text
crear diccionario resultado = {}

para cada década:
    crear diccionario acumulador del periodo

    para cada nombre activo en esa década:
        inicial = primera letra
        si la inicial no existe:
            crear clave con valor 0
        sumar frecuencia a esa clave

    para cada inicial acumulada:
        si la inicial no existe en resultado:
            crear lista vacía
        añadir tupla (década, frecuencia_acumulada)

devolver resultado
```

## 6.5 Tarea 5
Reutilizando la función anterior y dado un género devuelve un diccionario en el que a cada década le hace corresponder la letra más frecuente y su porcentaje respecto al total de nombres de esa década.

```text
usar el diccionario de la tarea 4
crear diccionario resultado = {}

para cada década:
    total = 0
    letra_max = "-"
    frecuencia_max = 0

    para cada inicial del diccionario:
        buscar la tupla correspondiente a esa década
        sumar su frecuencia al total
        si esa frecuencia es mayor que frecuencia_max:
            actualizar letra_max y frecuencia_max

    si total > 0:
        porcentaje = frecuencia_max * 100 / total
    si no:
        porcentaje = 0

    resultado[década] = (letra_max, porcentaje)

devolver resultado
```

## 6.6 Tarea 6
Un nombre compuesto es el que está formado por dos, como Juan Carlos o José Cristóbal. Vamos a ver la evolución de los nombres compuestos a lo largo del tiempo por género. Para ello primero calcularemos un diccionario en el que cada década le corresponde una dupla con dos contadores: frecuencia de nombres simples y compuestos. Utilice esa información para devolver en una lista ordenada temporalmente el porcentaje de nombres simples y compuestos.

```text
crear lista resultado

para cada década:
    frecuencia_simples = 0
    frecuencia_compuestos = 0

    para cada nombre activo en esa década:
        si el nombre es compuesto:
            sumar frecuencia a compuestos
        si no:
            sumar frecuencia a simples

    total = simples + compuestos
    calcular porcentaje de simples
    calcular porcentaje de compuestos

    guardar diccionario de la década

devolver lista temporal ordenada
```

## 6.7 Tarea 7
Es posible que también se haya evolucionado a nombres más cortos. Dado un género que puede ser None, devuelva una lista ordenada temporalmente por década con la longitud media de los nombres más frecuentes.

```text
crear lista resultado

para cada década:
    suma_ponderada = 0
    suma_frecuencias = 0

    para cada nombre activo:
        suma_ponderada += longitud_nombre * frecuencia
        suma_frecuencias += frecuencia

    si suma_frecuencias > 0:
        media = suma_ponderada / suma_frecuencias
    si no:
        media = 0

    guardar {"década": década, "longitud_media": media}

devolver lista
```

## 6.8 Tarea 8
Dado un valor n y un género devuelve los nombres que han estado al menos n décadas entre los más frecuentes.

```text
crear lista resultado

para cada nombre:
    contar décadas activas
    si el número de décadas activas es >= n:
        añadir nombre a resultado

ordenar resultado
devolver resultado
```

## 6.9 Tarea 9
Dado n y un género devuelva los nombres que estuvieron de moda las n primeras décadas o menos para después pasar al olvido.

```text
crear tramo inicial
crear tramo posterior

para cada nombre:
    comprobar presencia en el tramo inicial
    comprobar ausencia total en el tramo posterior
    si cumple ambas condiciones:
        añadir nombre a resultado

ordenar resultado
devolver resultado
```

## 6.10 Tarea 10
El problema contrario es los nombres que se han puesto de moda como máximo las últimas n décadas.

```text
calcular las últimas n décadas
crear lista resultado

para cada nombre:
    localizar la primera década activa
    si la primera década activa está dentro del tramo final:
        añadir nombre a resultado

devolver resultado
```

## 6.11 Tarea 11
Finalmente están los nombres que estuvieron de moda n décadas, desaparecieron m décadas y volvieron a resurgir.

```text
para cada nombre:
    crear lista booleana de estados por década
    buscar un bloque de presencia de longitud >= n
    después buscar un bloque de ausencia de longitud >= m
    después buscar una nueva presencia

    si el patrón completo existe:
        añadir nombre a resultado

devolver resultado
```

## 6.12 Tarea 12
Dada una lista de nombres representa gráficamente la tendencia de sus tantos por mil a lo largo del tiempo.

```text
crear lista series

para cada nombre seleccionado:
    crear lista de valores

    para cada década:
        buscar registro
        si existe:
            añadir tanto_por_mil
        si no existe:
            añadir None

    guardar serie terminada

devolver estructura para representar
```

## 6.13 Tarea 13
Dado n, devuelve una lista con los n nombres (de hombre o de mujer) que mayor incremento absoluto del tanto por mil tuvieron de una década a la siguiente.

```text
crear lista incrementos

para cada nombre:
    recorrer pares de décadas consecutivas
    calcular diferencia de tanto_por_mil
    si la diferencia es positiva:
        guardar fila del incremento

ordenar de mayor a menor
extraer top n
devolver lista
```

## 6.14 Tarea 14
Para ver cómo se han diversificado los nombres, calcula un diccionario tal que dado un género que puede ser None y un valor de n, devuelve para cada década la suma de los tanto por mil de los n nombres más comunes de esa década.

```text
crear lista resultado

para cada década:
    crear lista de candidatos

    para cada nombre activo:
        añadir tupla (nombre, tanto_por_mil, frecuencia)

    ordenar candidatos por tanto_por_mil descendente
    tomar los primeros n
    sumar sus tantos por mil
    guardar resultado de la década

devolver lista o diccionario equivalente
```

## 6.15 Tarea 15
Añade una función que haga una representación gráfica de esos valores respecto a las décadas.

```text
obtener resultados de la tarea 14
crear lista de décadas
crear lista de valores
entregar ambas listas a la capa de representación
```

## 7. Nomenclatura actual de la interfaz

La aplicación PySide6 usa esta nomenclatura visual:
- `Data`
- `Tops y filtros`
- `Simples / compuestos`
- `Longitud media`
- `Patrones`
- `Tendencias y diversificación`

La vista `Data`:
- es la primera del menú lateral
- es la vista inicial al arrancar
- muestra la tabla matricial del nomenclátor
- exporta el Excel visible

## 8. Ejecución

```bash
python src/main.py
```

## 9. Resumen técnico corto

```text
leer Excel
normalizar valores
crear objetos del dominio
almacenar objetos en diccionarios
filtrar colecciones
ordenar resultados
construir listas y diccionarios intermedios
representar tablas y gráficos
exportar estructuras a Excel
```
