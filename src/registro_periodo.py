from dataclasses import dataclass


@dataclass
class RegistroPeriodo:
    # Unidad mínima del dominio: una observación de un nombre en una década concreta.
    periodo: str
    frecuencia: int
    tanto_por_mil: float

    def como_fila(self) -> list:
        # Facilita la conversión directa a tabla o exportación.
        return [self.periodo, self.frecuencia, self.tanto_por_mil]
