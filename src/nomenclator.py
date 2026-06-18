from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from openpyxl import Workbook

from nombre import Nombre
from registro_periodo import RegistroPeriodo


class Nomenclator:
    PERIODOS_REALES = [
        "ANTES DE 1930",
        "1930 a 1939",
        "1940 a 1949",
        "1950 a 1959",
        "1960 a 1969",
        "1970 a 1979",
        "1980 a 1989",
        "1990 a 1999",
        "2000 a 2009",
        "2010 a 2019",
        "2020, 2021 y 2022",
    ]

    def __init__(self, periodos: list[str] | None = None) -> None:
        self.periodos = periodos or list(self.PERIODOS_REALES)
        self.nombres: dict[tuple[str, str], Nombre] = {}

    @classmethod
    def cargar_excel(cls, ruta_archivo: str) -> "Nomenclator":
        from factoria import ExcelNomenclatorParser

        parser = ExcelNomenclatorParser()
        return parser.cargar_excel(ruta_archivo)

    def agregar_registro(self, texto: str, genero: str, periodo: str, frecuencia: int, tanto_por_mil: float) -> None:
        # Crea el nombre si todavía no existe y delega el alta del registro en el objeto Nombre.
        clave = (texto.strip().upper(), genero)
        if clave not in self.nombres:
            self.nombres[clave] = Nombre(texto=texto, genero=genero)

        registro = RegistroPeriodo(periodo=periodo, frecuencia=int(frecuencia), tanto_por_mil=float(tanto_por_mil))
        self.nombres[clave].agregar_registro(registro)

    def lista_nombres(self) -> list[Nombre]:
        nombres = list(self.nombres.values())
        nombres.sort(key=self._orden_alfabetico)
        return nombres

    def obtener_nombre(self, texto: str, genero: str | None = None) -> Nombre | None:
        texto_normalizado = texto.strip().upper()
        if genero is not None and genero != "Todos":
            return self.nombres.get((texto_normalizado, genero))

        for nombre in self.nombres.values():
            if nombre.texto == texto_normalizado:
                return nombre
        return None

    def filtrar_nombres(
        self,
        genero: str = "Todos",
        periodo: str = "Todos",
        texto_busqueda: str = "",
        minimo_periodos: int = 0,
        solo_compuestos: bool = False,
    ) -> list[Nombre]:
        resultados: list[Nombre] = []
        texto_normalizado = texto_busqueda.strip().upper()

        for nombre in self.lista_nombres():
            if genero != "Todos" and nombre.genero != genero:
                continue
            if texto_normalizado and texto_normalizado not in nombre.texto:
                continue
            if periodo != "Todos" and periodo not in nombre.registros:
                continue
            if minimo_periodos > 0 and nombre.num_periodos < minimo_periodos:
                continue
            if solo_compuestos and not nombre.es_compuesto:
                continue
            resultados.append(nombre)

        return resultados

    def nombres_por_periodo(self, periodo: str, genero: str = "Todos") -> list[Nombre]:
        return self.filtrar_nombres(genero=genero, periodo=periodo)

    def frecuencia_total(self, genero: str = "Todos") -> int:
        total = 0
        for nombre in self.filtrar_nombres(genero=genero):
            total += nombre.frecuencia_acumulada
        return total

    def nombre_mas_frecuente(self, genero: str = "Todos") -> Nombre | None:
        # 2.Dado un genero que puede ser None, devuelva cuál es el nombre de ese género con mayor frecuencia absoluta en todas las décadas.
        nombres = self.filtrar_nombres(genero=genero)
        if not nombres:
            return None
        nombres.sort(key=self._orden_frecuencia, reverse=True)
        return nombres[0]

    def top_n_nombres(self, n: int = 10, genero: str = "Todos") -> list[Nombre]:
        # 3.Dado un género que puede ser None, ¿Cuáles son los n nombres más usados (frecuencia absoluta) en todo el histórico para ese género?
        nombres = self.filtrar_nombres(genero=genero)
        nombres.sort(key=self._orden_top, reverse=True)
        return nombres[:n]

    def acumulados_por_inicial_y_periodo(self, genero: str = "Todos") -> dict[str, list[tuple[str, int]]]:
        # 4.Dado un género que puede ser None devuelve un diccionario en el que asocia a cada inicial de nombre una lista con tuplas de valores que acumule para cada década la frecuencia absoluta de los nombres que empiezan por esa inicial.
        resultados: dict[str, list[tuple[str, int]]] = {}
        for periodo in self.periodos:
            acumulados_periodo: dict[str, int] = {}
            for nombre in self.filtrar_nombres(genero=genero, periodo=periodo):
                registro = nombre.registro_en(periodo)
                if registro is None or not nombre.texto:
                    continue
                inicial = nombre.texto[0]
                if inicial not in acumulados_periodo:
                    acumulados_periodo[inicial] = 0
                acumulados_periodo[inicial] += registro.frecuencia
            for inicial, valor in acumulados_periodo.items():
                if inicial not in resultados:
                    resultados[inicial] = []
                resultados[inicial].append((periodo, valor))
        return resultados

    def acumulado_por_inicial(self, genero: str = "Todos") -> dict[str, int]:
        acumulados: dict[str, int] = defaultdict(int)
        for nombre in self.filtrar_nombres(genero=genero):
            if not nombre.texto:
                continue
            inicial = nombre.texto[0]
            acumulados[inicial] += nombre.frecuencia_acumulada
        pares = list(acumulados.items())
        pares.sort(key=self._orden_par_entero, reverse=True)
        return dict(pares)

    def inicial_mas_frecuente_y_porcentaje_por_periodo(self, genero: str = "Todos") -> dict[str, tuple[str, float]]:
        # 5.Reutilizando la función anterior y dado un género devuelve un diccionario en el que a cada década le hace corresponder la letra más frecuente y su porcentaje respecto al total de nombres de esa década.
        acumulados = self.acumulados_por_inicial_y_periodo(genero=genero)
        resultados: dict[str, tuple[str, float]] = {}
        for periodo in self.periodos:
            letra = "-"
            frecuencia = 0
            total = 0
            for inicial, serie in acumulados.items():
                for periodo_serie, valor in serie:
                    if periodo_serie != periodo:
                        continue
                    total += valor
                    if valor > frecuencia:
                        letra = inicial
                        frecuencia = valor
                    break
            porcentaje = 0.0
            if total > 0:
                porcentaje = frecuencia * 100.0 / total
            resultados[periodo] = (letra, porcentaje)
        return resultados

    def letra_mas_frecuente_por_periodo(self, genero: str = "Todos") -> list[dict]:
        acumulados = self.acumulados_por_inicial_y_periodo(genero=genero)
        porcentajes = self.inicial_mas_frecuente_y_porcentaje_por_periodo(genero=genero)
        resultados: list[dict] = []
        for periodo in self.periodos:
            letra = "-"
            frecuencia = 0
            for inicial, serie in acumulados.items():
                for periodo_serie, valor in serie:
                    if periodo_serie != periodo:
                        continue
                    if valor > frecuencia:
                        letra = inicial
                        frecuencia = valor
                    break

            resultados.append(
                {
                    "periodo": periodo,
                    "letra": letra,
                    "frecuencia": frecuencia,
                    "porcentaje": porcentajes[periodo][1],
                }
            )
        return resultados

    def evolucion_simples_compuestos(self, genero: str = "Todos") -> list[dict]:
        evolucion: list[dict] = []
        for periodo in self.periodos:
            total_simples = 0
            total_compuestos = 0
            num_simples = 0
            num_compuestos = 0
            for nombre in self.filtrar_nombres(genero=genero, periodo=periodo):
                registro = nombre.registro_en(periodo)
                if registro is None:
                    continue
                if nombre.es_compuesto:
                    total_compuestos += registro.frecuencia
                    num_compuestos += 1
                else:
                    total_simples += registro.frecuencia
                    num_simples += 1

            evolucion.append(
                {
                    "periodo": periodo,
                    "frecuencia_simples": total_simples,
                    "frecuencia_compuestos": total_compuestos,
                    "num_simples": num_simples,
                    "num_compuestos": num_compuestos,
                }
            )
        return evolucion

    def porcentajes_simples_compuestos_por_periodo(self, genero: str = "Todos") -> list[dict]:
        # 6.Un nombre compuesto es el que está formado por dos, como Juan Carlos o José Cristóbal. Vamos a ver la evolución de los nombres compuestos a lo largo del tiempo por género. Para ello primero calcularemos un diccionario en el que cada década le corresponde una dupla con dos contadores: frecuencia de nombres simples y compuestos. Utilice esa información para devolver en una lista ordenada temporalmente el porcentaje de nombres simples y compuestos.
        resultados: list[dict] = []
        for item in self.evolucion_simples_compuestos(genero=genero):
            total = item["frecuencia_simples"] + item["frecuencia_compuestos"]
            porcentaje_simples = 0.0
            porcentaje_compuestos = 0.0
            if total > 0:
                porcentaje_simples = item["frecuencia_simples"] * 100.0 / total
                porcentaje_compuestos = item["frecuencia_compuestos"] * 100.0 / total
            resultados.append(
                {
                    "periodo": item["periodo"],
                    "porcentaje_simples": porcentaje_simples,
                    "porcentaje_compuestos": porcentaje_compuestos,
                    "frecuencia_simples": item["frecuencia_simples"],
                    "frecuencia_compuestos": item["frecuencia_compuestos"],
                }
            )
        return resultados

    def longitud_media_por_periodo(self, genero: str = "Todos") -> list[dict]:
        # 7.Es posible que también se haya evolucionado a nombres más cortos. Dado un género que puede ser None, devuelva una lista ordenada temporalmente por década con la longitud media de los nombres más frecuentes.

        resultados: list[dict] = []
        for periodo in self.periodos:
            suma_ponderada = 0
            total_frecuencia = 0
            for nombre in self.filtrar_nombres(genero=genero, periodo=periodo):
                registro = nombre.registro_en(periodo)
                if registro is None:
                    continue
                suma_ponderada += nombre.longitud * registro.frecuencia
                total_frecuencia += registro.frecuencia

            media = 0.0
            if total_frecuencia > 0:
                media = suma_ponderada / total_frecuencia

            resultados.append(
                {
                    "periodo": periodo,
                    "longitud_media": media,
                }
            )
        return resultados

    def presentes_al_menos_n_periodos(self, n: int, genero: str = "Todos") -> list[Nombre]:
        # 8.Dado un valor n y un género devuelve los nombres que han estado al menos n décadas entre los más frecuentes.
        resultados: list[Nombre] = []
        for nombre in self.filtrar_nombres(genero=genero):
            if nombre.num_periodos >= n:
                resultados.append(nombre)
        resultados.sort(key=self._orden_periodos_y_frecuencia, reverse=True)
        return resultados

    def de_moda_al_principio(self, n: int, genero: str = "Todos") -> list[Nombre]: 
        # 9.Dado n y un género devuelva los nombres que estuvieron de moda las n primeras décadas o menos para después pasar al olvido.
        resultados: list[Nombre] = []
        primeros_periodos = self.periodos[: max(0, n)]
        resto_periodos = self.periodos[max(0, n) :]

        for nombre in self.filtrar_nombres(genero=genero):
            aparece_pronto = True
            for periodo in primeros_periodos:
                if periodo not in nombre.registros:
                    aparece_pronto = False
                    break
            if not aparece_pronto:
                continue

            desaparece_despues = True
            for periodo in resto_periodos:
                if periodo in nombre.registros:
                    desaparece_despues = False
                    break
            if desaparece_despues:
                resultados.append(nombre)

        resultados.sort(key=self._orden_frecuencia, reverse=True)
        return resultados

    def de_moda_al_final(self, n: int, genero: str = "Todos") -> list[Nombre]:
        # 10.El problema contrario es los nombres que se han puesto de moda como máximo las últimas n décadas.
        resultados: list[Nombre] = []
        ultimos_periodos = self.periodos[-max(0, n) :] if n > 0 else []
        previos = self.periodos[: len(self.periodos) - len(ultimos_periodos)]
        for nombre in self.filtrar_nombres(genero=genero):
            aparece_tarde = True
            for periodo in ultimos_periodos:
                if periodo not in nombre.registros:
                    aparece_tarde = False
                    break
            if not aparece_tarde:
                continue

            existia_antes = False
            for periodo in previos:
                if periodo in nombre.registros:
                    existia_antes = True
                    break
            if not existia_antes:
                resultados.append(nombre)

        resultados.sort(key=self._orden_frecuencia, reverse=True)
        return resultados

    def resurgen(self, n_periodos_moda: int = 2, m_periodos_ausencia: int = 2, genero: str = "Todos") -> list[Nombre]:
        # 11.Finalmente están los nombres que estuvieron de moda n décadas, desaparecieron m décadas y volvieron a resurgir.
        resultados: list[Nombre] = []
        for nombre in self.filtrar_nombres(genero=genero):
            estados: list[bool] = []
            for periodo in self.periodos:
                estados.append(periodo in nombre.registros)

            longitud_ronda = len(estados)
            for inicio in range(longitud_ronda):
                if not estados[inicio]:
                    continue

                fin_moda = inicio
                while fin_moda < longitud_ronda and estados[fin_moda]:
                    fin_moda += 1

                if fin_moda - inicio < n_periodos_moda:
                    continue

                inicio_ausencia = fin_moda
                fin_ausencia = inicio_ausencia
                while fin_ausencia < longitud_ronda and not estados[fin_ausencia]:
                    fin_ausencia += 1

                if fin_ausencia - inicio_ausencia < m_periodos_ausencia:
                    continue

                hay_regreso = False
                for indice in range(fin_ausencia, longitud_ronda):
                    if estados[indice]:
                        hay_regreso = True
                        break

                if hay_regreso:
                    resultados.append(nombre)
                    break

        resultados.sort(key=self._orden_periodos_y_frecuencia, reverse=True)
        return resultados

    def graficar_tendencia(
        self,
        nombres_seleccionados: list[tuple[str, str]],
        metrica: str = "tanto_por_mil",
    ) -> dict:
        # 12.Dada una lista de nombres representa gráficamente la tendencia de sus tantos por mil a lo largo del tiempo.
        series: list[dict] = []
        for texto, genero in nombres_seleccionados:
            nombre = self.obtener_nombre(texto, genero)
            if nombre is None:
                continue

            valores: list[float | None] = []
            for periodo in self.periodos:
                registro = nombre.registro_en(periodo)
                if registro is None:
                    valores.append(None)
                    continue

                if metrica == "frecuencia":
                    valores.append(float(registro.frecuencia))
                else:
                    valores.append(float(registro.tanto_por_mil))

            series.append(
                {
                    "nombre": nombre.texto,
                    "genero": nombre.genero,
                    "valores": valores,
                }
            )

        return {
            "periodos": list(self.periodos),
            "series": series,
            "metrica": metrica,
        }

    def mayores_incrementos(self, top_n: int = 10, genero: str = "Todos", metrica: str = "frecuencia") -> list[dict]:
        incrementos: list[dict] = []

        for nombre in self.filtrar_nombres(genero=genero):
            for indice in range(len(self.periodos) - 1):
                periodo_actual = self.periodos[indice]
                periodo_siguiente = self.periodos[indice + 1]
                registro_actual = nombre.registro_en(periodo_actual)
                registro_siguiente = nombre.registro_en(periodo_siguiente)

                if registro_actual is None or registro_siguiente is None:
                    continue

                valor_actual = float(registro_actual.frecuencia)
                valor_siguiente = float(registro_siguiente.frecuencia)
                if metrica == "tanto_por_mil":
                    valor_actual = float(registro_actual.tanto_por_mil)
                    valor_siguiente = float(registro_siguiente.tanto_por_mil)

                incremento = valor_siguiente - valor_actual
                if incremento > 0:
                    incrementos.append(
                        {
                            "nombre": nombre.texto,
                            "genero": nombre.genero,
                            "desde": periodo_actual,
                            "hasta": periodo_siguiente,
                            "incremento": incremento,
                        }
                    )

        incrementos.sort(key=self._orden_incremento, reverse=True)
        return incrementos[: max(0, top_n)]

    def mayores_incrementos_tanto_por_mil(self, top_n: int = 10, genero: str = "Todos") -> list[dict]:
        # 13.Dado n, devuelve una lista con los n nombres (de hombre o de mujer) que mayor incremento absoluto del tanto por mil tuvieron de una década a la siguiente.
        return self.mayores_incrementos(top_n=top_n, genero=genero, metrica="tanto_por_mil")

    def concentracion_top_n(self, n: int = 10, genero: str = "Todos") -> list[dict]:
        # 14.Para ver cómo se han diversificado los nombres, calcula un diccionario tal que dado un género que puede ser None y un valor de n, devuelve para cada década la suma de los tanto por mil de los n nombres más comunes de esa década.
        concentraciones: list[dict] = []
        for periodo in self.periodos:
            candidatos: list[tuple[str, float, int]] = []
            for nombre in self.filtrar_nombres(genero=genero, periodo=periodo):
                registro = nombre.registro_en(periodo)
                if registro is None:
                    continue
                candidatos.append((nombre.texto, registro.tanto_por_mil, registro.frecuencia))

            candidatos.sort(key=self._orden_candidato_concentracion, reverse=True)
            suma_tanto_por_mil = 0.0
            nombres_top: list[str] = []
            contador = 0
            for texto, tanto_por_mil, _frecuencia in candidatos:
                if contador >= n:
                    break
                suma_tanto_por_mil += tanto_por_mil
                nombres_top.append(texto)
                contador += 1

            concentraciones.append(
                {
                    "periodo": periodo,
                    "concentracion": suma_tanto_por_mil,
                    "nombres": nombres_top,
                }
            )
        return concentraciones

    def graficar_concentracion(self, n: int = 10, genero: str = "Todos") -> dict:
        # 15.Añade una función que haga una representación gráfica de esos valores respecto a las décadas.
        datos = self.concentracion_top_n(n=n, genero=genero)
        valores: list[float] = []
        for item in datos:
            valores.append(item["concentracion"])
        return {
            "periodos": list(self.periodos),
            "valores": valores,
            "n": n,
            "genero": genero,
        }

    def detalle_para_tabla(self, nombres: list[Nombre]) -> list[dict]:
        filas: list[dict] = []
        for nombre in nombres:
            filas.append(
                {
                    "nombre": nombre.texto,
                    "genero": nombre.genero,
                    "frecuencia_acumulada": nombre.frecuencia_acumulada,
                    "num_periodos": nombre.num_periodos,
                    "pico_tanto_por_mil": nombre.pico_tanto_por_mil,
                    "patron": self.etiqueta_patron(nombre),
                }
            )
        return filas

    def etiqueta_patron(self, nombre: Nombre) -> str:
        if nombre in self.de_moda_al_final(2, genero=nombre.genero):
            return "Reciente"
        if nombre in self.resurgen(2, 2, genero=nombre.genero):
            return "Resurgido"
        if nombre in self.de_moda_al_principio(2, genero=nombre.genero):
            return "Olvidado"
        if nombre.num_periodos >= 7:
            return "Persistente"
        if nombre.es_compuesto:
            return "Compuesto"
        return "Clásico"

    def resumen_nombre(self, nombre: Nombre) -> dict:
        return {
            "nombre": nombre.texto,
            "genero": nombre.genero,
            "frecuencia_acumulada": nombre.frecuencia_acumulada,
            "periodos_activos": nombre.num_periodos,
            "pico_tanto_por_mil": nombre.pico_tanto_por_mil,
            "ultimo_periodo": nombre.ultimo_periodo(self.periodos),
            "primer_periodo": nombre.primer_periodo(self.periodos),
            "variacion_maxima": nombre.mayor_variacion_consecutiva(self.periodos),
            "patron": self.etiqueta_patron(nombre),
        }

    def todas_las_filas(self, genero: str = "Todos", texto_busqueda: str = "") -> list[list]:
        filas: list[list] = []
        for nombre in self.filtrar_nombres(genero=genero, texto_busqueda=texto_busqueda):
            filas.extend(nombre.como_filas(self.periodos))
        return filas

    def cabecera_matriz_nomenclator(self) -> list[str]:
        cabecera = ["Nombre", "Género"]
        for periodo in self.periodos:
            cabecera.append(periodo)
        return cabecera

    def filas_matriz_nomenclator(self, nombres: list[Nombre] | None = None) -> list[list]:
        filas: list[list] = []
        nombres_a_exportar = nombres or self.lista_nombres()
        for nombre in nombres_a_exportar:
            fila = [nombre.texto, nombre.genero]
            for periodo in self.periodos:
                registro = nombre.registro_en(periodo)
                if registro is None:
                    fila.append(0)
                else:
                    fila.append(registro.frecuencia)
            filas.append(fila)
        return filas

    def exportar_excel(self, ruta_archivo: str, nombres: list[Nombre] | None = None) -> str:
        # 1.Escriba en un Excel la información de Nomenclator con una fila para cada nombre, y columnas con el género y los valores correspondientes a cada década.
        Path(ruta_archivo).parent.mkdir(parents=True, exist_ok=True)
        libro = Workbook()
        hoja_resumen = libro.active
        hoja_resumen.title = "Resumen"
        hoja_resumen.append(
            [
                "Nombre",
                "Género",
                "Frecuencia acumulada",
                "Periodos activos",
                "Pico por 1.000",
                "Patrón",
            ]
        )

        nombres_a_exportar = nombres or self.lista_nombres()
        for nombre in nombres_a_exportar:
            resumen = self.resumen_nombre(nombre)
            hoja_resumen.append(
                [
                    resumen["nombre"],
                    resumen["genero"],
                    resumen["frecuencia_acumulada"],
                    resumen["periodos_activos"],
                    round(resumen["pico_tanto_por_mil"], 2),
                    resumen["patron"],
                ]
            )

        hoja_detalle = libro.create_sheet("Detalle")
        hoja_detalle.append(
            [
                "Nombre",
                "Género",
                "Periodo",
                "Frecuencia",
                "Por 1.000",
                "Compuesto",
                "Longitud",
            ]
        )
        for nombre in nombres_a_exportar:
            for fila in nombre.como_filas(self.periodos):
                hoja_detalle.append(fila)

        hoja_concentracion = libro.create_sheet("Concentracion")
        hoja_concentracion.append(["Periodo", "Suma por 1.000 Top 10"])
        for item in self.concentracion_top_n(10):
            hoja_concentracion.append([item["periodo"], round(item["concentracion"], 2)])

        hoja_nomenclator = libro.create_sheet("Nomenclator")
        hoja_nomenclator.append(self.cabecera_matriz_nomenclator())
        for fila in self.filas_matriz_nomenclator(nombres_a_exportar):
            hoja_nomenclator.append(fila)

        libro.save(ruta_archivo)
        return ruta_archivo

    def _orden_alfabetico(self, nombre: Nombre) -> tuple[str, str]:
        return (nombre.texto, nombre.genero)

    def _orden_frecuencia(self, nombre: Nombre) -> int:
        return nombre.frecuencia_acumulada

    def _orden_top(self, nombre: Nombre) -> tuple[int, float]:
        return (nombre.frecuencia_acumulada, nombre.pico_tanto_por_mil)

    def _orden_par_entero(self, item: tuple[str, int]) -> int:
        return item[1]

    def _orden_periodos_y_frecuencia(self, nombre: Nombre) -> tuple[int, int]:
        return (nombre.num_periodos, nombre.frecuencia_acumulada)

    def _orden_incremento(self, item: dict) -> float:
        return float(item["incremento"])

    def _orden_candidato_concentracion(self, item: tuple[str, float, int]) -> tuple[float, int]:
        return (item[1], item[2])
