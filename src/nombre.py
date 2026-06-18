from __future__ import annotations

from registro_periodo import RegistroPeriodo


class Nombre:
    # Representa un nombre concreto y concentra toda su información histórica.
    def __init__(self, texto: str, genero: str) -> None:
        self.texto = texto.strip().upper()
        self.genero = genero
        self.registros: dict[str, RegistroPeriodo] = {}

    def agregar_registro(self, registro: RegistroPeriodo) -> None:
        # Cada periodo se guarda una sola vez; el último valor leído prevalece.
        self.registros[registro.periodo] = registro

    @property
    def frecuencia_acumulada(self) -> int:
        total = 0
        for registro in self.registros.values():
            total += registro.frecuencia
        return total

    @property
    def num_periodos(self) -> int:
        return len(self.registros)

    @property
    def es_compuesto(self) -> bool:
        return " " in self.texto or "-" in self.texto

    @property
    def longitud(self) -> int:
        # La longitud ignora espacios y guiones para comparar nombres simples y compuestos.
        texto_limpio = self.texto.replace(" ", "").replace("-", "")
        return len(texto_limpio)

    @property
    def pico_tanto_por_mil(self) -> float:
        pico = 0.0
        for registro in self.registros.values():
            if registro.tanto_por_mil > pico:
                pico = registro.tanto_por_mil
        return pico

    def registro_en(self, periodo: str) -> RegistroPeriodo | None:
        return self.registros.get(periodo)

    def ultimo_periodo(self, periodos_globales: list[str]) -> str:
        ultimo = "N/D"
        for periodo in periodos_globales:
            if periodo in self.registros:
                ultimo = periodo
        return ultimo

    def primer_periodo(self, periodos_globales: list[str]) -> str:
        for periodo in periodos_globales:
            if periodo in self.registros:
                return periodo
        return "N/D"

    def periodos_activos(self, periodos_globales: list[str]) -> list[str]:
        activos: list[str] = []
        for periodo in periodos_globales:
            if periodo in self.registros:
                activos.append(periodo)
        return activos

    def mayor_variacion_consecutiva(self, periodos_globales: list[str], metrica: str = "tanto_por_mil") -> float:
        # Reinicia la comparación cuando hay huecos entre décadas para no mezclar tramos separados.
        variacion_maxima = 0.0
        ultimo_valor: float | None = None
        for periodo in periodos_globales:
            registro = self.registro_en(periodo)
            if registro is None:
                ultimo_valor = None
                continue

            valor_actual = float(registro.tanto_por_mil)
            if metrica == "frecuencia":
                valor_actual = float(registro.frecuencia)

            if ultimo_valor is not None:
                diferencia = abs(valor_actual - ultimo_valor)
                if diferencia > variacion_maxima:
                    variacion_maxima = diferencia
            ultimo_valor = valor_actual
        return variacion_maxima

    def como_filas(self, periodos_globales: list[str]) -> list[list]:
        # Genera una representación tabular lista para exportación o tablas detalladas.
        filas: list[list] = []
        for periodo in periodos_globales:
            registro = self.registro_en(periodo)
            if registro is None:
                continue
            filas.append(
                [
                    self.texto,
                    self.genero,
                    periodo,
                    registro.frecuencia,
                    registro.tanto_por_mil,
                    self.es_compuesto,
                    self.longitud,
                ]
            )
        return filas
