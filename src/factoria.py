from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from nomenclator import Nomenclator


class ExcelNomenclatorParser:
    # Se encarga únicamente de leer el Excel y transformar cada celda relevante
    # en registros del modelo de dominio.
    MAPA_GENEROS = {
        "HOMBRES": "Hombre",
        "MUJERES": "Mujer",
    }

    MAPA_PERIODOS = {
        "ANTES DE 1930": "ANTES DE 1930",
        "1930 A 1939": "1930 a 1939",
        "1940 A 1949": "1940 a 1949",
        "1950 A 1959": "1950 a 1959",
        "1960 A 1969": "1960 a 1969",
        "1970 A 1979": "1970 a 1979",
        "1980 A 1989": "1980 a 1989",
        "1990 A 1999": "1990 a 1999",
        "2000 A 2009": "2000 a 2009",
        "2010 A 2019": "2010 a 2019",
        "2020, 2021 Y 2022": "2020, 2021 y 2022",
    }

    def cargar_excel(self, ruta_archivo: str) -> Nomenclator:
        # Recorre hojas, bloques de décadas y filas válidas para poblar el nomenclátor.
        libro = load_workbook(ruta_archivo, data_only=True)
        nomenclator = Nomenclator()

        for hoja in libro.worksheets:
            genero = self._normalizar_genero(hoja.title)
            columnas_bloque = self._detectar_bloques(hoja)

            for bloque in columnas_bloque:
                periodo = bloque["periodo"]
                columna_nombre = bloque["columna_nombre"]
                columna_frecuencia = columna_nombre + 1
                columna_tanto_por_mil = columna_nombre + 2

                for fila in range(3, hoja.max_row + 1):
                    nombre = self._normalizar_texto(hoja.cell(row=fila, column=columna_nombre).value)
                    if not nombre:
                        continue

                    frecuencia = self._a_entero(hoja.cell(row=fila, column=columna_frecuencia).value)
                    tanto_por_mil = self._a_float(hoja.cell(row=fila, column=columna_tanto_por_mil).value)
                    nomenclator.agregar_registro(nombre, genero, periodo, frecuencia, tanto_por_mil)

        return nomenclator

    def _detectar_bloques(self, hoja) -> list[dict]:
        # Cada bloque empieza donde la fila 2 contiene la cabecera "NOMBRE".
        bloques: list[dict] = []
        for columna in range(2, hoja.max_column + 1):
            encabezado_bloque = self._normalizar_texto(hoja.cell(row=2, column=columna).value)
            if encabezado_bloque != "NOMBRE":
                continue

            periodo = self._buscar_periodo_superior(hoja, columna)
            if periodo:
                bloques.append(
                    {
                        "periodo": periodo,
                        "columna_nombre": columna,
                    }
                )

        bloques.sort(key=self._orden_bloque)
        return bloques

    def _orden_bloque(self, item: dict) -> int:
        return Nomenclator.PERIODOS_REALES.index(item["periodo"])

    def _buscar_periodo_superior(self, hoja, columna: int) -> str:
        # Busca hacia la izquierda el título de periodo que gobierna el bloque.
        for columna_busqueda in range(columna, 1, -1):
            texto = self._normalizar_texto(hoja.cell(row=1, column=columna_busqueda).value)
            if not texto:
                continue
            periodo = self._normalizar_periodo(texto)
            if periodo:
                return periodo
        return ""

    def _normalizar_periodo(self, texto: str) -> str:
        texto = texto.replace("NACIDOS EN AÑOS ", "")
        texto = texto.replace("NACIDAS EN AÑOS ", "")
        texto = texto.replace("NACIDOS ", "")
        texto = texto.replace("NACIDAS ", "")
        texto = texto.strip()
        return self.MAPA_PERIODOS.get(texto, texto)

    def _normalizar_genero(self, texto: str) -> str:
        texto_limpio = self._normalizar_texto(texto)
        return self.MAPA_GENEROS.get(texto_limpio, texto)

    def _normalizar_texto(self, valor) -> str:
        # Homogeneiza el texto para que las claves del modelo sean consistentes.
        if valor is None:
            return ""
        texto = str(valor).strip().upper()
        while "  " in texto:
            texto = texto.replace("  ", " ")
        return texto

    def _a_entero(self, valor) -> int:
        if valor is None or valor == "":
            return 0
        if isinstance(valor, str):
            texto = valor.replace(".", "").replace(",", ".")
            return int(float(texto))
        return int(float(valor))

    def _a_float(self, valor) -> float:
        if valor is None or valor == "":
            return 0.0
        if isinstance(valor, str):
            texto = valor.replace(".", "").replace(",", ".")
            return float(texto)
        return float(valor)


class NomenclatorFactory:
    # Decide si se puede construir el modelo desde Excel real o si debe devolver
    # un objeto vacío acompañado de un mensaje de estado.
    def __init__(self) -> None:
        self.parser_excel = ExcelNomenclatorParser()

    def crear_nomenclator(self, ruta_excel: str | None = None) -> tuple[Nomenclator, str]:
        if not ruta_excel:
            return Nomenclator(), "Excel no indicado"

        ruta = Path(ruta_excel)
        if not ruta.exists():
            return Nomenclator(), f"Excel no encontrado: {ruta.name}"

        try:
            nomenclator = self.parser_excel.cargar_excel(str(ruta))
        except Exception as error:
            return Nomenclator(), f"Error al leer Excel: {error}"

        return nomenclator, f"Excel real: {ruta.name}"
