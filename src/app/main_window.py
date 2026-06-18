from __future__ import annotations

import argparse
from pathlib import Path

import sys


def construir_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Aplicación de escritorio para analizar el nomenclátor histórico.")
    parser.add_argument("--excel", type=str, default="", help="Ruta al Excel real del nomenclátor.")
    return parser.parse_args()


def resolver_ruta_excel(argumentos: argparse.Namespace) -> str | None:
    if argumentos.excel:
        return argumentos.excel

    ruta_por_defecto = Path(__file__).resolve().parents[2] / "data" / "frecuencia_nombres.xlsx"
    if ruta_por_defecto.exists():
        return str(ruta_por_defecto)
    return None


def main() -> None:
    run_pyside_app()


if __name__ == "__main__":
    pass


# -----------------------------
# Implementación PySide6
# -----------------------------

from dataclasses import dataclass

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from openpyxl import Workbook, load_workbook
from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtGui import QFont, QIntValidator
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QApplication,
    QAbstractItemView,
    QButtonGroup,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QStatusBar,
    QSlider,
    QTableView,
    QVBoxLayout,
    QWidget,
    QHeaderView,
)


class Palette:
    # La app mantiene dos paletas coherentes para cambiar el tema sin tocar la lógica de vistas.
    THEMES = {
        "oscuro": {
            "FONDO": "#0B1220",
            "FONDO_SECUNDARIO": "#111827",
            "PANEL": "#172033",
            "PANEL_ELEVADO": "#1E293B",
            "BORDE": "#2B3A55",
            "ACENTO": "#38BDF8",
            "ACENTO_SECUNDARIO": "#22C55E",
            "TEXTO": "#E5EEF8",
            "TEXTO_SECUNDARIO": "#A8B3C7",
            "AVISO": "#F59E0B",
            "ERROR": "#EF4444",
            "ALT_FILA": "rgba(255, 255, 255, 0.02)",
            "PRIMARIO_TEXTO": "#08111D",
        },
        "claro": {
            "FONDO": "#EEF3F9",
            "FONDO_SECUNDARIO": "#F8FBFF",
            "PANEL": "#FFFFFF",
            "PANEL_ELEVADO": "#F5F8FC",
            "BORDE": "#C7D3E3",
            "ACENTO": "#0EA5E9",
            "ACENTO_SECUNDARIO": "#16A34A",
            "TEXTO": "#102033",
            "TEXTO_SECUNDARIO": "#526277",
            "AVISO": "#D97706",
            "ERROR": "#DC2626",
            "ALT_FILA": "rgba(16, 32, 51, 0.03)",
            "PRIMARIO_TEXTO": "#F8FBFF",
        },
    }
    MODE = "oscuro"

    @classmethod
    def set_mode(cls, mode: str) -> None:
        if mode not in cls.THEMES:
            mode = "oscuro"
        cls.MODE = mode
        theme = cls.THEMES[mode]
        for key, value in theme.items():
            setattr(cls, key, value)


Palette.set_mode("claro")


class NumberFormatter:
    # Centraliza el formato visual para que tablas, tarjetas y estado usen el mismo criterio.
    @staticmethod
    def integer(value) -> str:
        try:
            numero = int(round(float(value)))
        except (TypeError, ValueError):
            return "0"
        texto = f"{numero:,}"
        return texto.replace(",", ".")

    @staticmethod
    def decimal_2(value) -> str:
        return NumberFormatter.decimal(value, 2)

    @staticmethod
    def decimal_1(value) -> str:
        return NumberFormatter.decimal(value, 1)

    @staticmethod
    def decimal(value, decimals: int) -> str:
        try:
            numero = float(value)
        except (TypeError, ValueError):
            return "0,00"
        texto = f"{numero:,.{decimals}f}"
        texto = texto.replace(",", "X")
        texto = texto.replace(".", ",")
        texto = texto.replace("X", ".")
        return texto

    @staticmethod
    def percent_1(value) -> str:
        return f"{NumberFormatter.decimal(value, 1)} %"


def build_stylesheet() -> str:
    # El QSS se genera dinámicamente a partir de la paleta activa.
    return f"""
    QMainWindow, QWidget#centralRoot {{
        background-color: {Palette.FONDO};
        color: {Palette.TEXTO};
    }}
    QWidget {{
        color: {Palette.TEXTO};
        font-family: "Segoe UI";
        font-size: 13px;
    }}
    QFrame#sidebar {{
        background-color: {Palette.FONDO_SECUNDARIO};
        border-right: 1px solid {Palette.BORDE};
    }}
    QFrame#headerBar {{
        background-color: {Palette.FONDO_SECUNDARIO};
        border: 1px solid {Palette.BORDE};
        border-radius: 16px;
    }}
    QFrame#card {{
        background-color: {Palette.PANEL};
        border: 1px solid {Palette.BORDE};
        border-radius: 16px;
    }}
    QFrame#elevatedCard {{
        background-color: {Palette.PANEL_ELEVADO};
        border: 1px solid {Palette.BORDE};
        border-radius: 16px;
    }}
    QLabel[role="eyebrow"] {{
        color: {Palette.ACENTO};
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.6px;
    }}
    QLabel[role="title"] {{
        color: {Palette.TEXTO};
        font-size: 27px;
        font-weight: 700;
    }}
    QLabel[role="sectionTitle"] {{
        color: {Palette.TEXTO};
        font-size: 18px;
        font-weight: 700;
    }}
    QLabel[role="sectionSubtitle"] {{
        color: {Palette.TEXTO_SECUNDARIO};
        font-size: 12px;
    }}
    QLabel[role="cardLabel"] {{
        color: {Palette.TEXTO_SECUNDARIO};
        font-size: 12px;
        font-weight: 600;
    }}
    QLabel[role="cardValue"] {{
        color: {Palette.TEXTO};
        font-size: 24px;
        font-weight: 700;
    }}
    QLabel[role="helper"] {{
        color: {Palette.TEXTO_SECUNDARIO};
        font-size: 12px;
    }}
    QLabel[role="statusInfo"] {{
        color: {Palette.TEXTO_SECUNDARIO};
    }}
    QLabel[role="statusSuccess"] {{
        color: {Palette.ACENTO_SECUNDARIO};
    }}
    QLabel[role="statusWarning"] {{
        color: {Palette.AVISO};
    }}
    QLabel[role="statusError"] {{
        color: {Palette.ERROR};
    }}
    QPushButton {{
        background-color: {Palette.PANEL_ELEVADO};
        color: {Palette.TEXTO};
        border: 1px solid {Palette.BORDE};
        border-radius: 12px;
        padding: 10px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        border-color: {Palette.ACENTO};
    }}
    QPushButton:pressed {{
        background-color: {Palette.FONDO_SECUNDARIO};
    }}
    QPushButton[kind="primary"] {{
        background-color: {Palette.ACENTO};
        color: {Palette.PRIMARIO_TEXTO};
        border-color: {Palette.ACENTO};
    }}
    QPushButton[kind="primary"]:hover {{
        background-color: #67cff9;
    }}
    QPushButton[kind="secondary"] {{
        background-color: transparent;
        color: {Palette.TEXTO};
    }}
    QPushButton[nav="true"] {{
        text-align: left;
        padding: 12px 14px;
        border-radius: 14px;
        background-color: transparent;
        color: {Palette.TEXTO_SECUNDARIO};
        border: 1px solid transparent;
    }}
    QPushButton[nav="true"]:checked {{
        background-color: {Palette.PANEL};
        color: {Palette.TEXTO};
        border-color: {Palette.BORDE};
    }}
    QLineEdit, QComboBox, QListWidget, QTableView {{
        background-color: {Palette.PANEL_ELEVADO};
        color: {Palette.TEXTO};
        border: 1px solid {Palette.BORDE};
        border-radius: 12px;
        padding: 8px 10px;
        selection-background-color: {Palette.ACENTO};
        selection-color: {Palette.PRIMARIO_TEXTO};
    }}
    QLineEdit:focus, QComboBox:focus, QListWidget:focus, QTableView:focus {{
        border-color: {Palette.ACENTO};
    }}
    QComboBox::drop-down {{
        width: 30px;
        border: none;
    }}
    QComboBox QAbstractItemView {{
        background-color: {Palette.PANEL_ELEVADO};
        color: {Palette.TEXTO};
        border: 1px solid {Palette.BORDE};
        selection-background-color: {Palette.ACENTO};
        selection-color: {Palette.PRIMARIO_TEXTO};
    }}
    QHeaderView::section {{
        background-color: {Palette.FONDO_SECUNDARIO};
        color: {Palette.TEXTO};
        border: none;
        border-bottom: 1px solid {Palette.BORDE};
        padding: 10px;
        font-weight: 700;
    }}
    QTableView {{
        gridline-color: {Palette.BORDE};
        alternate-background-color: {Palette.ALT_FILA};
    }}
    QTableView::item {{
        padding: 8px;
        border: none;
    }}
    QScrollArea {{
        border: none;
        background: transparent;
    }}
    QStatusBar {{
        background-color: {Palette.FONDO_SECUNDARIO};
        color: {Palette.TEXTO_SECUNDARIO};
        border-top: 1px solid {Palette.BORDE};
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {Palette.BORDE};
        border-radius: 3px;
    }}
    QSlider::sub-page:horizontal {{
        background: {Palette.ACENTO};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {Palette.PANEL};
        border: 2px solid {Palette.ACENTO};
        width: 16px;
        margin: -6px 0;
        border-radius: 8px;
    }}
    """


def normalize_text(value) -> str:
    # Normaliza textos de entrada para búsquedas, claves y etiquetas.
    if value is None:
        return ""
    text = str(value).strip()
    while "  " in text:
        text = text.replace("  ", " ")
    return text


def normalize_key(value: str) -> str:
    return normalize_text(value).upper()


def create_gender_combo() -> QComboBox:
    combo = QComboBox()
    combo.addItems(["Todos", "Hombre", "Mujer"])
    return combo


def create_int_input(default_text: str, placeholder: str) -> QLineEdit:
    line_edit = QLineEdit(default_text)
    validator = QIntValidator(1, 999)
    line_edit.setValidator(validator)
    line_edit.setPlaceholderText(placeholder)
    return line_edit


class IntegerSlider(QWidget):
    # Selector entero reutilizable para todos los parámetros n de la interfaz.
    def __init__(self, minimum: int, maximum: int, value: int) -> None:
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(minimum)
        self.slider.setMaximum(maximum)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(1)
        self.slider.setTickInterval(1)
        self.slider.setValue(value)
        layout.addWidget(self.slider, 1)

        self.value_label = QLabel(str(value))
        self.value_label.setProperty("role", "cardLabel")
        self.value_label.setMinimumWidth(28)
        layout.addWidget(self.value_label, 0, Qt.AlignRight)

        self.slider.valueChanged.connect(self._sync_label)

    def _sync_label(self, value: int) -> None:
        self.value_label.setText(str(value))

    def value(self) -> int:
        return int(self.slider.value())

    def set_value(self, value: int) -> None:
        self.slider.setValue(value)


def wrap_field(label_text: str, widget: QWidget) -> QWidget:
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    label = QLabel(label_text)
    label.setProperty("role", "helper")
    layout.addWidget(label)
    layout.addWidget(widget)
    return container


def parse_positive_integer(line_edit: QLineEdit, field_name: str) -> tuple[int | None, str | None]:
    # Reutiliza la validación básica de campos numéricos en toda la UI.
    text = line_edit.text().strip()
    if not text:
        return None, f"Introduce un valor válido para {field_name}"
    try:
        value = int(text)
    except ValueError:
        return None, f"Introduce un valor válido para {field_name}"
    if value <= 0:
        return None, f"Introduce un valor válido para {field_name}"
    return value, None


@dataclass
class PeriodRecord:
    period: str
    frequency: int
    per_mille: float


class HistoricalName:
    # Encapsula un nombre y toda su serie histórica por décadas.
    def __init__(self, text: str, gender: str) -> None:
        self.key = normalize_key(text)
        self.display_name = self._build_display_name(text)
        self.gender = gender
        self.records: dict[str, PeriodRecord] = {}

    def _build_display_name(self, text: str) -> str:
        clean_text = normalize_text(text)
        if clean_text == clean_text.upper():
            return clean_text.title()
        return clean_text

    def add_record(self, record: PeriodRecord) -> None:
        self.records[record.period] = record

    @property
    def total_frequency(self) -> int:
        total = 0
        for record in self.records.values():
            total += record.frequency
        return total

    @property
    def active_decades_count(self) -> int:
        return len(self.records)

    @property
    def is_compound(self) -> bool:
        return " " in self.display_name or "-" in self.display_name

    @property
    def length(self) -> int:
        compact = self.display_name.replace(" ", "").replace("-", "")
        return len(compact)

    @property
    def peak_per_mille(self) -> float:
        peak = 0.0
        for record in self.records.values():
            if record.per_mille > peak:
                peak = record.per_mille
        return peak

    def record_in(self, period: str) -> PeriodRecord | None:
        return self.records.get(period)

    def first_active_period(self, all_periods: list[str]) -> str:
        for period in all_periods:
            if period in self.records:
                return period
        return "N/D"

    def last_active_period(self, all_periods: list[str]) -> str:
        last_period = "N/D"
        for period in all_periods:
            if period in self.records:
                last_period = period
        return last_period

    def active_indexes(self, all_periods: list[str]) -> list[int]:
        indexes: list[int] = []
        for index, period in enumerate(all_periods):
            if period in self.records:
                indexes.append(index)
        return indexes

    def presence_states(self, all_periods: list[str]) -> list[bool]:
        states: list[bool] = []
        for period in all_periods:
            states.append(period in self.records)
        return states


class NameAnalyticsService:
    # Reúne toda la lógica analítica para que las vistas solo pidan datos listos para pintar.
    DEFAULT_PERIODS = [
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

    def __init__(self, periods: list[str] | None = None) -> None:
        self.periods = periods or list(self.DEFAULT_PERIODS)
        self.names: dict[tuple[str, str], HistoricalName] = {}

    def add_record(self, text: str, gender: str, period: str, frequency: int, per_mille: float) -> None:
        key = (normalize_key(text), gender)
        if key not in self.names:
            self.names[key] = HistoricalName(text, gender)
        self.names[key].add_record(PeriodRecord(period, int(frequency), float(per_mille)))

    def all_names(self) -> list[HistoricalName]:
        names = list(self.names.values())
        names.sort(key=self._sort_by_name)
        return names

    def filter_names(self, gender: str = "Todos") -> list[HistoricalName]:
        normalized_gender = self.normalize_gender(gender)
        names: list[HistoricalName] = []
        for name in self.all_names():
            if normalized_gender != "Todos" and name.gender != normalized_gender:
                continue
            names.append(name)
        return names

    def normalize_gender(self, gender: str | None) -> str:
        if gender is None:
            return "Todos"
        clean_gender = normalize_text(gender)
        if clean_gender == "":
            return "Todos"
        return clean_gender

    def available_initials(self) -> list[str]:
        initials: list[str] = []
        seen: set[str] = set()
        for name in self.all_names():
            if not name.display_name:
                continue
            initial = name.display_name[0].upper()
            if initial in seen:
                continue
            initials.append(initial)
            seen.add(initial)
        initials.sort()
        return initials

    def available_name_labels(self, gender: str = "Todos") -> list[str]:
        labels: list[str] = []
        names = self.filter_names(gender)
        normalized_gender = self.normalize_gender(gender)
        for name in names:
            if normalized_gender == "Todos":
                labels.append(f"{name.display_name} ({name.gender})")
            else:
                labels.append(name.display_name)
        labels.sort(key=str.upper)
        return labels

    def resolve_selection(self, input_text: str, gender: str = "Todos") -> tuple[str, str] | None:
        clean_input = normalize_text(input_text)
        if not clean_input:
            return None
        normalized_gender = self.normalize_gender(gender)
        if clean_input.endswith(")") and "(" in clean_input:
            opening = clean_input.rfind("(")
            name_text = clean_input[:opening].strip()
            gender_text = clean_input[opening + 1 : -1].strip()
            if gender_text in ("Hombre", "Mujer"):
                return self._resolve_exact_name(name_text, gender_text)
        if normalized_gender != "Todos":
            return self._resolve_exact_name(clean_input, normalized_gender)
        matches: list[tuple[str, str]] = []
        for name in self.all_names():
            if normalize_key(name.display_name) == normalize_key(clean_input):
                matches.append((name.key, name.gender))
        if len(matches) == 1:
            return matches[0]
        return None

    def _resolve_exact_name(self, text: str, gender: str) -> tuple[str, str] | None:
        normalized = normalize_key(text)
        key = (normalized, gender)
        if key in self.names:
            return key
        for name in self.filter_names(gender):
            if normalize_key(name.display_name) == normalized:
                return name.key, name.gender
        return None

    def get_name(self, key_text: str, gender: str) -> HistoricalName | None:
        return self.names.get((normalize_key(key_text), gender))

    def name_display(self, key_text: str, gender: str) -> str:
        name = self.get_name(key_text, gender)
        if name is None:
            return normalize_text(key_text)
        return name.display_name

    def top_historical(self, n: int, gender: str = "Todos") -> list[dict]:
        # 3.Dado un género que puede ser None, ¿Cuáles son los n nombres más usados (frecuencia absoluta) en todo el histórico para ese género?
        candidates = self.filter_names(gender)
        candidates.sort(key=self._sort_top_historical, reverse=True)
        rows: list[dict] = []
        count = 0
        for name in candidates:
            if count >= n:
                break
            rows.append(self._name_row(name))
            count += 1
        return rows

    def names_by_initial_and_decade(self, initial: str, decade: str, gender: str = "Todos") -> list[dict]:
        rows: list[dict] = []
        initial_upper = normalize_text(initial).upper()
        for name in self.filter_names(gender):
            if not name.display_name.upper().startswith(initial_upper):
                continue
            record = name.record_in(decade)
            if record is None:
                continue
            rows.append(
                {
                    "nombre": name.display_name,
                    "genero": name.gender,
                    "decada": decade,
                    "frecuencia_absoluta": record.frequency,
                    "tanto_por_mil": record.per_mille,
                    "numero_decadas_activas": name.active_decades_count,
                }
            )
        rows.sort(key=self._sort_initial_decade, reverse=True)
        return rows

    def simple_compound_evolution(self, gender: str = "Todos") -> list[dict]:
        # 6.Un nombre compuesto es el que está formado por dos, como Juan Carlos o José Cristóbal. Vamos a ver la evolución de los nombres compuestos a lo largo del tiempo por género. Para ello primero calcularemos un diccionario en el que cada década le corresponde una dupla con dos contadores: frecuencia de nombres simples y compuestos. Utilice esa información para devolver en una lista ordenada temporalmente el porcentaje de nombres simples y compuestos.
        rows: list[dict] = []
        for period in self.periods:
            simple_frequency = 0
            compound_frequency = 0
            simple_names = 0
            compound_names = 0
            for name in self.filter_names(gender):
                record = name.record_in(period)
                if record is None:
                    continue
                if name.is_compound:
                    compound_frequency += record.frequency
                    compound_names += 1
                else:
                    simple_frequency += record.frequency
                    simple_names += 1
            total_frequency = simple_frequency + compound_frequency
            simple_pct = 0.0
            compound_pct = 0.0
            if total_frequency > 0:
                simple_pct = simple_frequency * 100.0 / total_frequency
                compound_pct = compound_frequency * 100.0 / total_frequency
            rows.append(
                {
                    "decada": period,
                    "frecuencia_simples": simple_frequency,
                    "frecuencia_compuestos": compound_frequency,
                    "nombres_simples": simple_names,
                    "nombres_compuestos": compound_names,
                    "porcentaje_simples": simple_pct,
                    "porcentaje_compuestos": compound_pct,
                    "frecuencia_total": total_frequency,
                }
            )
        return rows

    def simple_compound_summary_for_decade(self, decade: str, gender: str = "Todos") -> dict:
        rows = self.simple_compound_evolution(gender)
        for row in rows:
            if row["decada"] == decade:
                return row
        return {
            "decada": decade,
            "frecuencia_simples": 0,
            "frecuencia_compuestos": 0,
            "nombres_simples": 0,
            "nombres_compuestos": 0,
            "porcentaje_simples": 0.0,
            "porcentaje_compuestos": 0.0,
            "frecuencia_total": 0,
        }

    def average_length_by_decade(self, gender: str = "Todos") -> list[dict]:
        # 7.Es posible que también se haya evolucionado a nombres más cortos. Dado un género que puede ser None, devuelva una lista ordenada temporalmente por década con la longitud media de los nombres más frecuentes.
        rows: list[dict] = []
        for period in self.periods:
            weighted_sum = 0
            total_frequency = 0
            for name in self.filter_names(gender):
                record = name.record_in(period)
                if record is None:
                    continue
                weighted_sum += name.length * record.frequency
                total_frequency += record.frequency
            average_length = 0.0
            if total_frequency > 0:
                average_length = weighted_sum / total_frequency
            rows.append({"decada": period, "longitud_media": average_length})
        return rows

    def average_length_summary(self, gender: str = "Todos") -> dict:
        rows = self.average_length_by_decade(gender)
        maximum_label = "N/D"
        minimum_label = "N/D"
        maximum_value = -1.0
        minimum_value = 999999.0
        total = 0.0
        count = 0
        for row in rows:
            value = row["longitud_media"]
            if value <= 0:
                continue
            if value > maximum_value:
                maximum_value = value
                maximum_label = row["decada"]
            if value < minimum_value:
                minimum_value = value
                minimum_label = row["decada"]
            total += value
            count += 1
        global_average = 0.0
        if count > 0:
            global_average = total / count
        return {
            "decada_maxima": maximum_label,
            "valor_maximo": maximum_value if maximum_value >= 0 else 0.0,
            "decada_minima": minimum_label,
            "valor_minimo": minimum_value if minimum_value < 999999.0 else 0.0,
            "media_global": global_average,
        }

    def names_at_least_n_decades(self, n: int, gender: str = "Todos") -> list[dict]:
        # 8.Dado un valor n y un género devuelve los nombres que han estado al menos n décadas entre los más frecuentes.
        rows: list[dict] = []
        for name in self.filter_names(gender):
            if name.active_decades_count < n:
                continue
            rows.append(self._pattern_row(name, "Persistencia"))
        rows.sort(key=self._sort_by_decades_and_frequency, reverse=True)
        return rows

    def early_fashion_then_forgotten(self, n: int, gender: str = "Todos") -> list[dict]:
        # 9.Dado n y un género devuelva los nombres que estuvieron de moda las n primeras décadas o menos para después pasar al olvido.
        rows: list[dict] = []
        limit = min(max(n, 1), len(self.periods))
        for name in self.filter_names(gender):
            active_indexes = name.active_indexes(self.periods)
            if not active_indexes:
                continue
            if max(active_indexes) < limit:
                rows.append(self._pattern_row(name, "Moda temprana y olvido posterior"))
        rows.sort(key=self._sort_by_decades_and_frequency, reverse=True)
        return rows

    def recent_fashion(self, n: int, gender: str = "Todos") -> list[dict]:
        # 10.El problema contrario es los nombres que se han puesto de moda como máximo las últimas n décadas.
        rows: list[dict] = []
        limit = min(max(n, 1), len(self.periods))
        threshold = len(self.periods) - limit
        for name in self.filter_names(gender):
            active_indexes = name.active_indexes(self.periods)
            if not active_indexes:
                continue
            if min(active_indexes) >= threshold:
                rows.append(self._pattern_row(name, "Moda reciente"))
        rows.sort(key=self._sort_by_decades_and_frequency, reverse=True)
        return rows

    def resurgence(self, n: int, m: int, gender: str = "Todos") -> list[dict]:
        # 11.Finalmente están los nombres que estuvieron de moda n décadas, desaparecieron m décadas y volvieron a resurgir.
        rows: list[dict] = []
        for name in self.filter_names(gender):
            if self._is_resurgent_name(name, n, m):
                rows.append(self._pattern_row(name, "Resurgimiento"))
        rows.sort(key=self._sort_by_decades_and_frequency, reverse=True)
        return rows

    def trend_series(self, selections: list[tuple[str, str]]) -> list[dict]:
        # 12.Dada una lista de nombres representa gráficamente la tendencia de sus tantos por mil a lo largo del tiempo.
        series: list[dict] = []
        for key_text, gender in selections:
            name = self.get_name(key_text, gender)
            if name is None:
                continue
            values: list[float | None] = []
            for period in self.periods:
                record = name.record_in(period)
                if record is None:
                    values.append(None)
                else:
                    values.append(record.per_mille)
            series.append({"nombre": name.display_name, "genero": name.gender, "valores": values})
        return series

    def top_absolute_per_mille_increase(self, n: int, gender: str = "Todos") -> list[dict]:
        # 13.Dado n, devuelve una lista con los n nombres (de hombre o de mujer) que mayor incremento absoluto del tanto por mil tuvieron de una década a la siguiente.
        rows: list[dict] = []
        for name in self.filter_names(gender):
            for index in range(len(self.periods) - 1):
                current_period = self.periods[index]
                next_period = self.periods[index + 1]
                current_record = name.record_in(current_period)
                next_record = name.record_in(next_period)
                if current_record is None or next_record is None:
                    continue
                increase = next_record.per_mille - current_record.per_mille
                if increase <= 0:
                    continue
                rows.append(
                    {
                        "nombre": name.display_name,
                        "genero": name.gender,
                        "decada_origen": current_period,
                        "decada_destino": next_period,
                        "incremento_maximo": increase,
                    }
                )
        rows.sort(key=self._sort_by_increase, reverse=True)
        return rows[:n]

    def diversification_top_n(self, n: int, gender: str = "Todos") -> list[dict]:
        # 14.Para ver cómo se han diversificado los nombres, calcula un diccionario tal que dado un género que puede ser None y un valor de n, devuelve para cada década la suma de los tanto por mil de los n nombres más comunes de esa década.
        rows: list[dict] = []
        for period in self.periods:
            candidates: list[tuple[str, float, int]] = []
            for name in self.filter_names(gender):
                record = name.record_in(period)
                if record is None:
                    continue
                candidates.append((name.display_name, record.per_mille, record.frequency))
            candidates.sort(key=self._sort_concentration_candidate, reverse=True)
            total_per_mille = 0.0
            count = 0
            for candidate in candidates:
                if count >= n:
                    break
                total_per_mille += candidate[1]
                count += 1
            rows.append({"decada": period, "tanto_por_mil": total_per_mille})
        return rows

    def nomenclator_matrix_rows(self, gender: str = "Todos") -> list[dict]:
        rows: list[dict] = []
        for name in self.filter_names(gender):
            row = {"nombre": name.display_name, "genero": name.gender}
            for period in self.periods:
                record = name.record_in(period)
                if record is None:
                    row[period] = 0
                else:
                    row[period] = record.frequency
            rows.append(row)
        return rows

    def export_nomenclator_matrix_excel(self, workbook_path: Path, gender: str = "Todos") -> Path:
        # 1.Escriba en un Excel la información de Nomenclator con una fila para cada nombre, y columnas con el género y los valores correspondientes a cada década.
        workbook_path.parent.mkdir(parents=True, exist_ok=True)
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Nomenclator"
        header = ["Nombre", "Género"]
        for period in self.periods:
            header.append(period)
        sheet.append(header)
        for row in self.nomenclator_matrix_rows(gender):
            values = [row["nombre"], row["genero"]]
            for period in self.periods:
                values.append(row[period])
            sheet.append(values)
        workbook.save(workbook_path)
        return workbook_path

    def inferred_pattern(self, name: HistoricalName) -> str:
        if self._is_recent_name(name, 2):
            return "Moda reciente"
        if self._is_resurgent_name(name, 2, 2):
            return "Resurgimiento"
        if self._is_early_name(name, 2):
            return "Olvido posterior"
        if name.active_decades_count >= 7:
            return "Persistencia"
        if name.is_compound:
            return "Compuesto"
        return "Clásico"

    def _is_early_name(self, name: HistoricalName, n: int) -> bool:
        active_indexes = name.active_indexes(self.periods)
        if not active_indexes:
            return False
        return max(active_indexes) < min(max(n, 1), len(self.periods))

    def _is_recent_name(self, name: HistoricalName, n: int) -> bool:
        active_indexes = name.active_indexes(self.periods)
        if not active_indexes:
            return False
        threshold = len(self.periods) - min(max(n, 1), len(self.periods))
        return min(active_indexes) >= threshold

    def _is_resurgent_name(self, name: HistoricalName, n: int, m: int) -> bool:
        # Detecta el patrón presencia -> ausencia prolongada -> reaparición.
        states = name.presence_states(self.periods)
        length = len(states)
        for start in range(length):
            if not states[start]:
                continue
            active_end = start
            while active_end < length and states[active_end]:
                active_end += 1
            if active_end - start < n:
                continue
            absence_end = active_end
            while absence_end < length and not states[absence_end]:
                absence_end += 1
            if absence_end - active_end < m:
                continue
            for return_index in range(absence_end, length):
                if states[return_index]:
                    return True
        return False

    def _name_row(self, name: HistoricalName) -> dict:
        return {
            "nombre": name.display_name,
            "genero": name.gender,
            "frecuencia_absoluta": name.total_frequency,
            "tanto_por_mil": name.peak_per_mille,
            "numero_decadas_activas": name.active_decades_count,
            "patron_detectado": self.inferred_pattern(name),
        }

    def _pattern_row(self, name: HistoricalName, pattern_label: str) -> dict:
        return {
            "nombre": name.display_name,
            "genero": name.gender,
            "frecuencia_absoluta": name.total_frequency,
            "numero_decadas_activas": name.active_decades_count,
            "primera_decada": name.first_active_period(self.periods),
            "ultima_decada": name.last_active_period(self.periods),
            "patron_detectado": pattern_label,
        }

    def _sort_by_name(self, name: HistoricalName) -> tuple[str, str]:
        return (name.display_name.upper(), name.gender)

    def _sort_top_historical(self, name: HistoricalName) -> tuple[int, float, int]:
        return (name.total_frequency, name.peak_per_mille, name.active_decades_count)

    def _sort_initial_decade(self, row: dict) -> tuple[int, float]:
        return (row["frecuencia_absoluta"], row["tanto_por_mil"])

    def _sort_by_decades_and_frequency(self, row: dict) -> tuple[int, int]:
        return (row["numero_decadas_activas"], row["frecuencia_absoluta"])

    def _sort_by_increase(self, row: dict) -> float:
        return row["incremento_maximo"]

    def _sort_concentration_candidate(self, row: tuple[str, float, int]) -> tuple[float, int]:
        return (row[1], row[2])


class ExcelHistoricalNamesFactory:
    # Lee el Excel real y lo transforma al modelo interno orientado a objetos.
    GENDER_MAP = {"HOMBRES": "Hombre", "MUJERES": "Mujer"}
    PERIOD_MAP = {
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

    def load(self, workbook_path: Path) -> NameAnalyticsService:
        workbook = load_workbook(workbook_path, data_only=True)
        service = NameAnalyticsService()
        for sheet in workbook.worksheets:
            gender = self.GENDER_MAP.get(normalize_key(sheet.title), normalize_text(sheet.title))
            blocks = self._detect_blocks(sheet)
            for block in blocks:
                period = block["periodo"]
                name_column = block["columna_nombre"]
                frequency_column = name_column + 1
                per_mille_column = name_column + 2
                for row in range(3, sheet.max_row + 1):
                    name_value = normalize_text(sheet.cell(row=row, column=name_column).value)
                    if not name_value:
                        continue
                    frequency = self._to_int(sheet.cell(row=row, column=frequency_column).value)
                    per_mille = self._to_float(sheet.cell(row=row, column=per_mille_column).value)
                    service.add_record(name_value, gender, period, frequency, per_mille)
        return service

    def _detect_blocks(self, sheet) -> list[dict]:
        blocks: list[dict] = []
        for column in range(2, sheet.max_column + 1):
            header = normalize_key(sheet.cell(row=2, column=column).value)
            if header != "NOMBRE":
                continue
            period = self._search_period(sheet, column)
            if period:
                blocks.append({"periodo": period, "columna_nombre": column})
        blocks.sort(key=self._sort_block)
        return blocks

    def _search_period(self, sheet, column: int) -> str:
        for lookup_column in range(column, 1, -1):
            text = normalize_text(sheet.cell(row=1, column=lookup_column).value)
            if not text:
                continue
            normalized = self._normalize_period(text)
            if normalized:
                return normalized
        return ""

    def _normalize_period(self, text: str) -> str:
        normalized = normalize_key(text)
        normalized = normalized.replace("NACIDOS EN AÑOS ", "")
        normalized = normalized.replace("NACIDAS EN AÑOS ", "")
        normalized = normalized.replace("NACIDOS ", "")
        normalized = normalized.replace("NACIDAS ", "")
        normalized = normalized.strip()
        return self.PERIOD_MAP.get(normalized, "")

    def _sort_block(self, block: dict) -> int:
        return NameAnalyticsService.DEFAULT_PERIODS.index(block["periodo"])

    def _to_int(self, value) -> int:
        if value is None or value == "":
            return 0
        if isinstance(value, str):
            return int(float(value.replace(".", "").replace(",", ".")))
        return int(float(value))

    def _to_float(self, value) -> float:
        if value is None or value == "":
            return 0.0
        if isinstance(value, str):
            return float(value.replace(".", "").replace(",", "."))
        return float(value)


class FakeDatasetFactory:
    # Respaldo para abrir la aplicación con contenido incluso si falla la carga real.
    def create(self) -> NameAnalyticsService:
        service = NameAnalyticsService()
        self._load_male_names(service)
        self._load_female_names(service)
        return service

    def _load_male_names(self, service: NameAnalyticsService) -> None:
        self._add_sequence(service, "Antonio", "Hombre", [0, 1, 2, 3, 4, 5, 6, 7, 8], 54000, -2500, 138.0, -6.5)
        self._add_sequence(service, "Jose", "Hombre", [0, 1, 2, 3, 4, 5, 6, 7, 8], 52000, -2200, 132.0, -5.8)
        self._add_sequence(service, "Francisco", "Hombre", [0, 1, 2, 3, 4, 5], 36000, -2800, 98.0, -8.0)
        self._add_sequence(service, "Juan", "Hombre", [0, 1, 2, 3, 4, 5, 6], 41000, -2100, 105.0, -6.1)
        self._add_sequence(service, "Miguel Angel", "Hombre", [3, 4, 5, 6], 23000, 900, 60.0, 3.0)
        self._add_sequence(service, "Alejandro", "Hombre", [7, 8, 9, 10], 12000, 3000, 28.0, 10.0)
        self._add_sequence(service, "Hugo", "Hombre", [1, 2, 8, 9, 10], 11000, 2500, 18.0, 7.0)
        self._add_sequence(service, "Enzo", "Hombre", [9, 10], 7000, 2600, 9.0, 4.5)
        self._add_sequence(service, "Thiago", "Hombre", [9, 10], 6500, 2400, 8.5, 4.2)
        self._add_sequence(service, "Julio Cesar", "Hombre", [0, 1], 9500, -1200, 22.0, -2.5)

    def _load_female_names(self, service: NameAnalyticsService) -> None:
        self._add_sequence(service, "Maria", "Mujer", [0, 1, 2, 3, 4, 5, 6, 7], 61000, -2600, 145.0, -6.0)
        self._add_sequence(service, "Carmen", "Mujer", [0, 1, 2, 3, 4], 42000, -2500, 101.0, -7.0)
        self._add_sequence(service, "Maria Carmen", "Mujer", [0, 1, 2, 3], 38000, -3000, 94.0, -9.0)
        self._add_sequence(service, "Ana", "Mujer", [2, 3, 4, 5, 6], 27000, 1200, 66.0, 2.0)
        self._add_sequence(service, "Laura", "Mujer", [6, 7, 8], 16000, 2200, 37.0, 6.2)
        self._add_sequence(service, "Lucia", "Mujer", [7, 8, 9, 10], 13000, 2800, 31.0, 8.5)
        self._add_sequence(service, "Mia", "Mujer", [9, 10], 6800, 2400, 7.5, 4.4)
        self._add_sequence(service, "Vega", "Mujer", [9, 10], 6400, 2300, 6.8, 4.1)
        self._add_sequence(service, "Ines", "Mujer", [1, 2, 8, 9], 9000, 2300, 20.0, 6.3)
        self._add_sequence(service, "Maria Pilar", "Mujer", [0, 1, 2], 21000, -1800, 53.0, -4.5)

    def _add_sequence(self, service: NameAnalyticsService, name: str, gender: str, indexes: list[int], base_frequency: int, frequency_step: int, base_per_mille: float, per_mille_step: float) -> None:
        offset = 0
        for index in indexes:
            period = service.periods[index]
            frequency = base_frequency + frequency_step * offset
            per_mille = base_per_mille + per_mille_step * offset
            if frequency < 800:
                frequency = 800
            if per_mille < 0.5:
                per_mille = 0.5
            service.add_record(name, gender, period, frequency, round(per_mille, 2))
            offset += 1


class DataProvider:
    # Decide si la app trabaja con Excel real o con datos simulados.
    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.service = NameAnalyticsService()
        self.source_description = ""
        self.load()

    def load(self) -> None:
        excel_path = self.project_root / "data" / "frecuencia_nombres.xlsx"
        if excel_path.exists():
            try:
                self.service = ExcelHistoricalNamesFactory().load(excel_path)
                self.source_description = f"Datos cargados desde {excel_path.name}"
                return
            except Exception as error:
                self.service = FakeDatasetFactory().create()
                self.source_description = f"Datos simulados activos por error de carga: {error}"
                return
        self.service = FakeDatasetFactory().create()
        self.source_description = "Datos simulados activos"


class TableColumn:
    def __init__(self, key: str, title: str, formatter=None, numeric: bool = False) -> None:
        self.key = key
        self.title = title
        self.formatter = formatter
        self.numeric = numeric


class SimpleTableModel(QAbstractTableModel):
    # Modelo genérico para reutilizar tablas sin duplicar código por vista.
    def __init__(self, columns: list[TableColumn], rows: list[dict] | None = None) -> None:
        super().__init__()
        self.columns = columns
        self.rows = rows or []

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return len(self.rows)

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        if parent.isValid():
            return 0
        return len(self.columns)

    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal:
            return self.columns[section].title
        return str(section + 1)

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if not index.isValid():
            return None
        row = self.rows[index.row()]
        column = self.columns[index.column()]
        value = row.get(column.key, "")
        if role == Qt.DisplayRole:
            if column.formatter is not None:
                return column.formatter(value)
            return str(value)
        if role == Qt.TextAlignmentRole and column.numeric:
            return int(Qt.AlignRight | Qt.AlignVCenter)
        return None

    def set_rows(self, rows: list[dict]) -> None:
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()


class SectionCard(QFrame):
    # Contenedor visual base para mantener la jerarquía de bloques consistente.
    def __init__(self, title: str, subtitle: str = "", elevated: bool = False) -> None:
        super().__init__()
        self.setObjectName("elevatedCard" if elevated else "card")
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(18, 18, 18, 18)
        root_layout.setSpacing(14)

        title_label = QLabel(title)
        title_label.setProperty("role", "sectionTitle")
        root_layout.addWidget(title_label)

        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setProperty("role", "sectionSubtitle")
            subtitle_label.setWordWrap(True)
            root_layout.addWidget(subtitle_label)

        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(14)
        root_layout.addLayout(self.content_layout)


class InfoCard(QFrame):
    def __init__(self, label_text: str, initial_value: str = "--") -> None:
        super().__init__()
        self.setObjectName("elevatedCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        label = QLabel(label_text)
        label.setProperty("role", "cardLabel")
        layout.addWidget(label)

        self.value_label = QLabel(initial_value)
        self.value_label.setProperty("role", "cardValue")
        layout.addWidget(self.value_label)

    def set_value(self, value: str) -> None:
        self.value_label.setText(value)


class ChartWidget(QFrame):
    # Envuelve matplotlib con el estilo común de la aplicación.
    def __init__(self, minimum_height: int = 320) -> None:
        super().__init__()
        self.setObjectName("elevatedCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        self.figure = Figure(figsize=(5, 3), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(minimum_height)
        layout.addWidget(self.canvas)

    def clear_with_message(self, message: str) -> None:
        # Muestra un estado vacío sin que cada vista tenga que gestionar un eje especial.
        self.figure.clear()
        axis = self.figure.add_subplot(111)
        axis.set_facecolor(Palette.PANEL_ELEVADO)
        axis.axis("off")
        axis.text(0.5, 0.5, message, color=Palette.TEXTO_SECUNDARIO, ha="center", va="center", fontsize=12, transform=axis.transAxes)
        self.figure.patch.set_facecolor(Palette.PANEL_ELEVADO)
        self.canvas.draw_idle()

    def create_axis(self, title: str = ""):
        self.figure.clear()
        self.figure.patch.set_facecolor(Palette.PANEL_ELEVADO)
        axis = self.figure.add_subplot(111)
        self.style_axis(axis, title)
        return axis

    def style_axis(self, axis, title: str = "") -> None:
        axis.set_facecolor(Palette.PANEL_ELEVADO)
        axis.set_title(title, loc="left", color=Palette.TEXTO, fontsize=12, fontweight="bold", pad=12)
        axis.tick_params(colors=Palette.TEXTO_SECUNDARIO)
        axis.yaxis.label.set_color(Palette.TEXTO_SECUNDARIO)
        axis.xaxis.label.set_color(Palette.TEXTO_SECUNDARIO)
        axis.grid(True, axis="y", color=Palette.BORDE, linestyle="--", alpha=0.35)
        for spine in axis.spines.values():
            spine.set_color(Palette.BORDE)

    def finalize(self) -> None:
        self.figure.tight_layout()
        self.canvas.draw_idle()


class HeaderBar(QFrame):
    # Cabecera global con contexto de sección y filtros transversales de la app.
    def __init__(self, current_gender: str, current_theme: str = "Claro") -> None:
        super().__init__()
        self.setObjectName("headerBar")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(18)

        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(4)

        eyebrow = QLabel("ANÁLISIS HISTÓRICO")
        eyebrow.setProperty("role", "eyebrow")
        title_layout.addWidget(eyebrow)

        self.title_label = QLabel("Tops y filtros")
        self.title_label.setProperty("role", "title")
        title_layout.addWidget(self.title_label)

        self.description_label = QLabel("")
        self.description_label.setProperty("role", "sectionSubtitle")
        self.description_label.setWordWrap(True)
        title_layout.addWidget(self.description_label)

        layout.addWidget(title_container, 1)

        filter_container = QWidget()
        filter_layout = QVBoxLayout(filter_container)
        filter_layout.setContentsMargins(0, 0, 0, 0)
        filter_layout.setSpacing(6)
        filter_label = QLabel("Género global")
        filter_label.setProperty("role", "helper")
        filter_layout.addWidget(filter_label)
        self.gender_combo = create_gender_combo()
        self.gender_combo.setCurrentText(current_gender)
        filter_layout.addWidget(self.gender_combo)
        layout.addWidget(filter_container, 0)

        theme_container = QWidget()
        theme_layout = QVBoxLayout(theme_container)
        theme_layout.setContentsMargins(0, 0, 0, 0)
        theme_layout.setSpacing(6)
        theme_label = QLabel("Tema")
        theme_label.setProperty("role", "helper")
        theme_layout.addWidget(theme_label)
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Oscuro", "Claro"])
        self.theme_combo.setCurrentText(current_theme)
        theme_layout.addWidget(self.theme_combo)
        layout.addWidget(theme_container, 0)

    def set_section(self, title: str, description: str) -> None:
        self.title_label.setText(title)
        self.description_label.setText(description)

    def current_gender(self) -> str:
        return self.gender_combo.currentText()

    def current_theme(self) -> str:
        return self.theme_combo.currentText()


class Sidebar(QFrame):
    # Navegación principal compacta: una única entrada por sección funcional.
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("sidebar")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 18, 8, 22)
        layout.setSpacing(10)

        logo_path = Path(__file__).resolve().parent / "assets" / "nomenclator_logo.svg"
        if logo_path.exists():
            self.logo_widget = QSvgWidget(str(logo_path))
            self.logo_widget.setFixedSize(234, 62)
            layout.addWidget(self.logo_widget, 0, Qt.AlignLeft)
        else:
            self.logo_widget = None
            title = QLabel("Nomenclátor")
            title.setProperty("role", "sectionTitle")
            layout.addWidget(title)

            subtitle = QLabel("Práctica de nombres de pila por décadas")
            subtitle.setProperty("role", "sectionSubtitle")
            subtitle.setWordWrap(True)
            layout.addWidget(subtitle)

        self.separator = QFrame()
        self.separator.setFrameShape(QFrame.HLine)
        layout.addWidget(self.separator)
        self.refresh_theme()

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)
        self.buttons: dict[str, QPushButton] = {}
        layout.addStretch(0)

    def add_section(self, section_key: str, section_title: str) -> QPushButton:
        button = QPushButton(section_title)
        button.setCheckable(True)
        button.setProperty("nav", "true")
        button.setProperty("sectionKey", section_key)
        self.button_group.addButton(button)
        self.layout().addWidget(button)
        self.buttons[section_key] = button
        return button

    def set_active(self, section_key: str) -> None:
        if section_key in self.buttons:
            self.buttons[section_key].setChecked(True)

    def refresh_theme(self) -> None:
        self.separator.setStyleSheet(f"background:{Palette.BORDE}; max-height:1px; border:none;")


def create_table_view(model: SimpleTableModel) -> QTableView:
    table = QTableView()
    table.setModel(model)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setSelectionMode(QAbstractItemView.SingleSelection)
    table.setAlternatingRowColors(True)
    table.verticalHeader().setVisible(False)
    header = table.horizontalHeader()
    header.setSectionResizeMode(QHeaderView.ResizeToContents)
    header.setStretchLastSection(True)
    table.setSortingEnabled(False)
    return table


class BaseView(QWidget):
    # Base común para que todas las secciones compartan scroll, acceso a servicio y estado.
    TITLE = ""
    DESCRIPTION = ""

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__()
        self.main_window = main_window
        self.analytics = main_window.provider.service
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)

        self.body = QWidget()
        self.body_layout = QVBoxLayout(self.body)
        self.body_layout.setContentsMargins(0, 0, 0, 0)
        self.body_layout.setSpacing(16)

        self.scroll_area.setWidget(self.body)
        root_layout.addWidget(self.scroll_area)

    def apply_global_gender(self, gender: str) -> None:
        return

    def on_view_activated(self) -> None:
        return

    def set_status(self, message: str, level: str = "info") -> None:
        self.main_window.set_status(message, level)


class TopsView(BaseView):
    # Esta vista presenta en interfaz las tareas 1 y 2 del boletín.
    # Agrupa los dos análisis directos de ranking y filtrado.
    TITLE = "Tops y filtros"
    DESCRIPTION = "Consultas rápidas sobre ranking histórico y nombres filtrados por inicial, década y género."

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__(main_window)
        self._build_top_block()
        self._build_initial_block()
        self.apply_global_gender(self.main_window.global_gender())

    def _build_top_block(self) -> None:
        card = SectionCard("Top N histórico por género", "Consulta el ranking acumulado y revisa su distribución en un gráfico de barras horizontal.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.top_gender_combo = create_gender_combo()
        self.top_n_slider = IntegerSlider(1, 50, 10)
        self.top_run_button = QPushButton("Calcular top histórico")
        self.top_run_button.setProperty("kind", "primary")
        self.top_run_button.clicked.connect(self.run_top_query)
        self.top_toggle_chart_button = QPushButton("Ocultar gráfico")
        self.top_toggle_chart_button.setProperty("kind", "secondary")
        self.top_toggle_chart_button.setCheckable(True)
        self.top_toggle_chart_button.setChecked(True)
        self.top_toggle_chart_button.clicked.connect(self.toggle_top_chart)
        controls.addWidget(wrap_field("Género", self.top_gender_combo))
        controls.addWidget(wrap_field("N", self.top_n_slider))
        controls.addWidget(wrap_field("Acción", self.top_run_button))
        controls.addWidget(wrap_field("Visualización", self.top_toggle_chart_button))
        controls.addStretch(1)
        card.content_layout.addLayout(controls)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(14)
        self.top_table_model = SimpleTableModel(
            [
                TableColumn("nombre", "Nombre"),
                TableColumn("genero", "Género"),
                TableColumn("frecuencia_absoluta", "Frecuencia absoluta", NumberFormatter.integer, True),
                TableColumn("tanto_por_mil", "Tanto por mil", NumberFormatter.decimal_2, True),
                TableColumn("numero_decadas_activas", "Número de décadas activas", NumberFormatter.integer, True),
                TableColumn("patron_detectado", "Patrón detectado"),
            ]
        )
        self.top_table = create_table_view(self.top_table_model)
        self.top_chart = ChartWidget(360)
        content_layout.addWidget(self.top_table, 3)
        content_layout.addWidget(self.top_chart, 2)
        card.content_layout.addLayout(content_layout)

        self.top_status_label = QLabel("La consulta se ejecutará al abrir la sección.")
        self.top_status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.top_status_label)

    def _build_initial_block(self) -> None:
        card = SectionCard("Nombres más usados por inicial, década y género", "Filtra una década concreta y obtén la lista ordenada junto con el número total de resultados.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.initial_gender_combo = create_gender_combo()
        self.initial_combo = QComboBox()
        self.initial_combo.addItems(self.analytics.available_initials())
        self.decade_combo = QComboBox()
        self.decade_combo.addItems(self.analytics.periods)
        self.initial_run_button = QPushButton("Consultar nombres")
        self.initial_run_button.setProperty("kind", "primary")
        self.initial_run_button.clicked.connect(self.run_initial_query)
        self.initial_count_label = QLabel("0 resultados")
        self.initial_count_label.setProperty("role", "cardLabel")
        controls.addWidget(wrap_field("Género", self.initial_gender_combo))
        controls.addWidget(wrap_field("Inicial", self.initial_combo))
        controls.addWidget(wrap_field("Década", self.decade_combo))
        controls.addWidget(wrap_field("Acción", self.initial_run_button))
        controls.addStretch(1)
        controls.addWidget(self.initial_count_label)
        card.content_layout.addLayout(controls)

        self.initial_table_model = SimpleTableModel(
            [
                TableColumn("nombre", "Nombre"),
                TableColumn("genero", "Género"),
                TableColumn("decada", "Década"),
                TableColumn("frecuencia_absoluta", "Frecuencia absoluta", NumberFormatter.integer, True),
                TableColumn("tanto_por_mil", "Tanto por mil", NumberFormatter.decimal_2, True),
                TableColumn("numero_decadas_activas", "Número de décadas activas", NumberFormatter.integer, True),
            ]
        )
        self.initial_table = create_table_view(self.initial_table_model)
        card.content_layout.addWidget(self.initial_table)

        self.initial_status_label = QLabel("Filtra por inicial y década para ver resultados concretos.")
        self.initial_status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.initial_status_label)

    def run_top_query(self) -> None:
        value = self.top_n_slider.value()
        rows = self.analytics.top_historical(value, self.top_gender_combo.currentText())
        self.top_table_model.set_rows(rows)
        if not rows:
            self.top_chart.clear_with_message("No hay resultados con esos filtros")
            self.top_status_label.setProperty("role", "statusWarning")
            self.top_status_label.setText("No hay resultados con esos filtros.")
            self.top_status_label.style().polish(self.top_status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        axis = self.top_chart.create_axis("Frecuencia histórica acumulada")
        names: list[str] = []
        values: list[int] = []
        for row in rows:
            names.insert(0, row["nombre"])
            values.insert(0, row["frecuencia_absoluta"])
        positions = list(range(len(names)))
        axis.barh(positions, values, color=Palette.ACENTO)
        axis.set_yticks(positions)
        axis.set_yticklabels(names, color=Palette.TEXTO)
        axis.set_xlabel("Frecuencia absoluta")
        self.top_chart.finalize()
        self.top_status_label.setProperty("role", "statusSuccess")
        self.top_status_label.setText("Consulta ejecutada correctamente.")
        self.top_status_label.style().polish(self.top_status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def toggle_top_chart(self) -> None:
        visible = self.top_toggle_chart_button.isChecked()
        if visible:
            self.top_toggle_chart_button.setText("Ocultar gráfico")
        else:
            self.top_toggle_chart_button.setText("Mostrar gráfico")
        self.top_chart.setVisible(visible)

    def run_initial_query(self) -> None:
        decade = self.decade_combo.currentText()
        if not decade:
            self.initial_status_label.setProperty("role", "statusError")
            self.initial_status_label.setText("Selecciona una década.")
            self.initial_status_label.style().polish(self.initial_status_label)
            self.set_status("Selecciona una década", "error")
            return
        rows = self.analytics.names_by_initial_and_decade(self.initial_combo.currentText(), decade, self.initial_gender_combo.currentText())
        self.initial_table_model.set_rows(rows)
        self.initial_count_label.setText(f"{len(rows)} resultados")
        if not rows:
            self.initial_status_label.setProperty("role", "statusWarning")
            self.initial_status_label.setText("No hay resultados con esos filtros.")
            self.initial_status_label.style().polish(self.initial_status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        self.initial_status_label.setProperty("role", "statusSuccess")
        self.initial_status_label.setText("Consulta ejecutada correctamente.")
        self.initial_status_label.style().polish(self.initial_status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def apply_global_gender(self, gender: str) -> None:
        self.top_gender_combo.setCurrentText(gender)
        self.initial_gender_combo.setCurrentText(gender)
        self.run_top_query()
        self.run_initial_query()

    def on_view_activated(self) -> None:
        self.run_top_query()
        self.run_initial_query()


class SimpleCompoundView(BaseView):
    # Esta vista presenta en interfaz las tareas 3 y 4 del boletín.
    # Vista dedicada a comparar composición del nombre y su evolución temporal.
    TITLE = "Simples / compuestos"
    DESCRIPTION = "Evolución temporal y reparto por década de nombres simples y compuestos con lectura visual directa."

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__(main_window)
        self._build_view()
        self.apply_global_gender(self.main_window.global_gender())

    def _build_view(self) -> None:
        card = SectionCard("Evolución de nombres simples y compuestos", "Compara la evolución temporal y revisa el reparto puntual de la década seleccionada.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.gender_combo = create_gender_combo()
        self.decade_combo = QComboBox()
        self.decade_combo.addItems(self.analytics.periods)
        self.decade_combo.setCurrentText(self.analytics.periods[-1])
        self.update_button = QPushButton("Actualizar análisis")
        self.update_button.setProperty("kind", "primary")
        self.update_button.clicked.connect(self.refresh_content)
        controls.addWidget(wrap_field("Género", self.gender_combo))
        controls.addWidget(wrap_field("Década", self.decade_combo))
        controls.addWidget(wrap_field("Acción", self.update_button))
        controls.addStretch(1)
        card.content_layout.addLayout(controls)

        self.main_chart = ChartWidget(360)
        card.content_layout.addWidget(self.main_chart)

        lower_layout = QHBoxLayout()
        lower_layout.setSpacing(14)
        self.pie_chart = ChartWidget(280)
        lower_layout.addWidget(self.pie_chart, 2)

        summary_container = QWidget()
        summary_layout = QVBoxLayout(summary_container)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(12)
        self.total_card = InfoCard("Frecuencia total")
        self.simple_card = InfoCard("% simples")
        self.compound_card = InfoCard("% compuestos")
        self.simple_count_card = InfoCard("Nombres simples")
        self.compound_count_card = InfoCard("Nombres compuestos")
        summary_layout.addWidget(self.total_card)
        summary_layout.addWidget(self.simple_card)
        summary_layout.addWidget(self.compound_card)
        summary_layout.addWidget(self.simple_count_card)
        summary_layout.addWidget(self.compound_count_card)
        lower_layout.addWidget(summary_container, 1)
        card.content_layout.addLayout(lower_layout)

        self.status_label = QLabel("La visualización se actualiza con el género y la década seleccionados.")
        self.status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.status_label)

    def refresh_content(self) -> None:
        evolution = self.analytics.simple_compound_evolution(self.gender_combo.currentText())
        if not evolution:
            self.main_chart.clear_with_message("No hay datos para representar")
            self.pie_chart.clear_with_message("No hay datos para representar")
            self.status_label.setProperty("role", "statusWarning")
            self.status_label.setText("No hay resultados con esos filtros.")
            self.status_label.style().polish(self.status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        axis = self.main_chart.create_axis("Evolución temporal de simples y compuestos")
        indexes = list(range(len(evolution)))
        simple_values: list[int] = []
        compound_values: list[int] = []
        labels: list[str] = []
        for row in evolution:
            simple_values.append(row["frecuencia_simples"])
            compound_values.append(row["frecuencia_compuestos"])
            labels.append(row["decada"])
        axis.plot(indexes, simple_values, color=Palette.ACENTO, linewidth=2.8, label="Simples")
        axis.fill_between(indexes, simple_values, color=Palette.ACENTO, alpha=0.18)
        axis.plot(indexes, compound_values, color=Palette.ACENTO_SECUNDARIO, linewidth=2.8, label="Compuestos")
        axis.fill_between(indexes, compound_values, color=Palette.ACENTO_SECUNDARIO, alpha=0.15)
        axis.set_xticks(indexes)
        axis.set_xticklabels(labels, rotation=25, ha="right")
        axis.set_ylabel("Frecuencia absoluta")
        legend = axis.legend(frameon=False, loc="upper right")
        for text in legend.get_texts():
            text.set_color(Palette.TEXTO)
        self.main_chart.finalize()

        summary = self.analytics.simple_compound_summary_for_decade(self.decade_combo.currentText(), self.gender_combo.currentText())
        self.pie_chart.figure.clear()
        self.pie_chart.figure.patch.set_facecolor(Palette.PANEL_ELEVADO)
        pie_axis = self.pie_chart.figure.add_subplot(111)
        pie_axis.set_facecolor(Palette.PANEL_ELEVADO)
        pie_axis.set_title(f"Reparto en {summary['decada']}", color=Palette.TEXTO, loc="left", fontsize=12, fontweight="bold", pad=12)
        values = [summary["frecuencia_simples"], summary["frecuencia_compuestos"]]
        if values[0] <= 0 and values[1] <= 0:
            pie_axis.axis("off")
            pie_axis.text(0.5, 0.5, "No hay datos para esa década", ha="center", va="center", color=Palette.TEXTO_SECUNDARIO)
        else:
            _wedges, _texts, autotexts = pie_axis.pie(values, labels=["Simples", "Compuestos"], colors=[Palette.ACENTO, Palette.ACENTO_SECUNDARIO], autopct="%1.1f%%", startangle=90, textprops={"color": Palette.TEXTO})
            for autotext in autotexts:
                autotext.set_color(Palette.FONDO)
                autotext.set_fontweight("bold")
        self.pie_chart.figure.tight_layout()
        self.pie_chart.canvas.draw_idle()

        self.total_card.set_value(NumberFormatter.integer(summary["frecuencia_total"]))
        self.simple_card.set_value(NumberFormatter.percent_1(summary["porcentaje_simples"]))
        self.compound_card.set_value(NumberFormatter.percent_1(summary["porcentaje_compuestos"]))
        self.simple_count_card.set_value(NumberFormatter.integer(summary["nombres_simples"]))
        self.compound_count_card.set_value(NumberFormatter.integer(summary["nombres_compuestos"]))
        self.status_label.setProperty("role", "statusSuccess")
        self.status_label.setText("Consulta ejecutada correctamente.")
        self.status_label.style().polish(self.status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def apply_global_gender(self, gender: str) -> None:
        self.gender_combo.setCurrentText(gender)
        self.refresh_content()

    def on_view_activated(self) -> None:
        self.refresh_content()


class AverageLengthView(BaseView):
    # Esta vista presenta en interfaz la tarea 5 del boletín.
    # Vista analítica centrada en una única métrica temporal: la longitud media.
    TITLE = "Longitud media"
    DESCRIPTION = "Seguimiento de la longitud media por década con resumen estadístico para lectura rápida."

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__(main_window)
        self._build_view()
        self.apply_global_gender(self.main_window.global_gender())

    def _build_view(self) -> None:
        card = SectionCard("Longitud media por década y género", "Se calcula una media ponderada por frecuencia para reflejar mejor el peso de los nombres más usados.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.gender_combo = create_gender_combo()
        self.update_button = QPushButton("Actualizar longitud media")
        self.update_button.setProperty("kind", "primary")
        self.update_button.clicked.connect(self.refresh_content)
        controls.addWidget(wrap_field("Género", self.gender_combo))
        controls.addWidget(wrap_field("Acción", self.update_button))
        controls.addStretch(1)
        card.content_layout.addLayout(controls)

        self.chart = ChartWidget(360)
        card.content_layout.addWidget(self.chart)

        lower_layout = QHBoxLayout()
        lower_layout.setSpacing(14)
        self.table_model = SimpleTableModel(
            [
                TableColumn("decada", "Década"),
                TableColumn("longitud_media", "Longitud media", NumberFormatter.decimal_2, True),
            ]
        )
        self.table_view = create_table_view(self.table_model)
        lower_layout.addWidget(self.table_view, 2)

        summary_container = QWidget()
        summary_layout = QVBoxLayout(summary_container)
        summary_layout.setContentsMargins(0, 0, 0, 0)
        summary_layout.setSpacing(12)
        self.maximum_card = InfoCard("Máximo")
        self.minimum_card = InfoCard("Mínimo")
        self.global_average_card = InfoCard("Media global")
        summary_layout.addWidget(self.maximum_card)
        summary_layout.addWidget(self.minimum_card)
        summary_layout.addWidget(self.global_average_card)
        lower_layout.addWidget(summary_container, 1)
        card.content_layout.addLayout(lower_layout)

        self.status_label = QLabel("Listo para calcular la longitud media por década.")
        self.status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.status_label)

    def refresh_content(self) -> None:
        rows = self.analytics.average_length_by_decade(self.gender_combo.currentText())
        self.table_model.set_rows(rows)
        if not rows:
            self.chart.clear_with_message("No hay datos para representar")
            self.status_label.setProperty("role", "statusWarning")
            self.status_label.setText("No hay resultados con esos filtros.")
            self.status_label.style().polish(self.status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        axis = self.chart.create_axis("Longitud media por década")
        indexes = list(range(len(rows)))
        values: list[float] = []
        labels: list[str] = []
        for row in rows:
            values.append(row["longitud_media"])
            labels.append(row["decada"])
        axis.plot(indexes, values, color=Palette.ACENTO, linewidth=3)
        axis.scatter(indexes, values, color=Palette.ACENTO_SECUNDARIO, s=40)
        axis.set_xticks(indexes)
        axis.set_xticklabels(labels, rotation=25, ha="right")
        axis.set_ylabel("Longitud media")
        self.chart.finalize()

        summary = self.analytics.average_length_summary(self.gender_combo.currentText())
        self.maximum_card.set_value(f"{summary['decada_maxima']} · {NumberFormatter.decimal_2(summary['valor_maximo'])}")
        self.minimum_card.set_value(f"{summary['decada_minima']} · {NumberFormatter.decimal_2(summary['valor_minimo'])}")
        self.global_average_card.set_value(NumberFormatter.decimal_2(summary["media_global"]))
        self.status_label.setProperty("role", "statusSuccess")
        self.status_label.setText("Consulta ejecutada correctamente.")
        self.status_label.style().polish(self.status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def apply_global_gender(self, gender: str) -> None:
        self.gender_combo.setCurrentText(gender)
        self.refresh_content()

    def on_view_activated(self) -> None:
        self.refresh_content()


class PatternQueryCard(SectionCard):
    # Este bloque reutilizable resuelve en interfaz las tareas 6, 7, 8 y 9.
    # Bloque reutilizable para los cuatro análisis de patrones.
    def __init__(self, view: "PatternsView", mode: str, title: str, subtitle: str) -> None:
        super().__init__(title, subtitle)
        self.view = view
        self.mode = mode
        self._build_content()

    def _build_content(self) -> None:
        controls = QHBoxLayout()
        controls.setSpacing(10)
        self.gender_combo = create_gender_combo()
        self.n_slider = IntegerSlider(1, len(self.view.analytics.periods), 3)
        controls.addWidget(wrap_field("Género", self.gender_combo))
        controls.addWidget(wrap_field("n", self.n_slider))

        self.m_input: QLineEdit | None = None
        if self.mode == "resurgence":
            self.m_input = create_int_input("2", "Valor de m")
            controls.addWidget(wrap_field("m", self.m_input))

        self.run_button = QPushButton("Calcular patrón")
        self.run_button.setProperty("kind", "primary")
        self.run_button.clicked.connect(self.calculate)
        controls.addWidget(wrap_field("Acción", self.run_button))
        controls.addStretch(1)
        self.content_layout.addLayout(controls)

        self.table_model = SimpleTableModel(
            [
                TableColumn("nombre", "Nombre"),
                TableColumn("genero", "Género"),
                TableColumn("frecuencia_absoluta", "Frecuencia absoluta", NumberFormatter.integer, True),
                TableColumn("numero_decadas_activas", "Décadas activas", NumberFormatter.integer, True),
                TableColumn("primera_decada", "Primera década"),
                TableColumn("ultima_decada", "Última década"),
                TableColumn("patron_detectado", "Patrón detectado"),
            ]
        )
        self.table_view = create_table_view(self.table_model)
        self.content_layout.addWidget(self.table_view)

        self.status_label = QLabel("Listo para calcular.")
        self.status_label.setProperty("role", "statusInfo")
        self.content_layout.addWidget(self.status_label)

    def calculate(self) -> None:
        n_value = self.n_slider.value()
        rows: list[dict] = []
        gender = self.gender_combo.currentText()
        if self.mode == "persistencia":
            rows = self.view.analytics.names_at_least_n_decades(n_value, gender)
        elif self.mode == "olvido":
            rows = self.view.analytics.early_fashion_then_forgotten(n_value, gender)
        elif self.mode == "reciente":
            rows = self.view.analytics.recent_fashion(n_value, gender)
        else:
            if self.m_input is None:
                self.status_label.setProperty("role", "statusError")
                self.status_label.setText("Falta el valor m.")
                self.status_label.style().polish(self.status_label)
                self.view.set_status("Falta el valor m", "error")
                return
            m_value, m_error = parse_positive_integer(self.m_input, "m")
            if m_error is not None:
                self.status_label.setProperty("role", "statusError")
                self.status_label.setText(m_error)
                self.status_label.style().polish(self.status_label)
                self.view.set_status(m_error, "error")
                return
            rows = self.view.analytics.resurgence(n_value, m_value, gender)
        self.table_model.set_rows(rows)
        if not rows:
            self.status_label.setProperty("role", "statusWarning")
            self.status_label.setText("No hay resultados con esos filtros.")
            self.status_label.style().polish(self.status_label)
            self.view.set_status("No hay resultados con esos filtros", "warning")
            return
        self.status_label.setProperty("role", "statusSuccess")
        self.status_label.setText("Consulta ejecutada correctamente.")
        self.status_label.style().polish(self.status_label)
        self.view.set_status("Consulta ejecutada correctamente", "success")

    def apply_gender(self, gender: str) -> None:
        self.gender_combo.setCurrentText(gender)
        self.calculate()


class PatternsView(BaseView):
    # Esta vista agrupa visualmente las tareas 6, 7, 8 y 9 del boletín.
    # Organiza los patrones como consultas independientes para evitar mezclar criterios.
    TITLE = "Patrones"
    DESCRIPTION = "Bloques independientes para persistencia, olvido temprano, moda reciente y resurgimiento."

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__(main_window)
        grid = QGridLayout()
        grid.setSpacing(16)
        self.body_layout.addLayout(grid)

        self.persist_card = PatternQueryCard(self, "persistencia", "Al menos N décadas entre los más frecuentes", "Detecta nombres con continuidad histórica sólida dentro del conjunto de nombres destacados.")
        self.forgotten_card = PatternQueryCard(self, "olvido", "Moda temprana y olvido posterior", "Nombres concentrados en las primeras N décadas y ausentes después.")
        self.recent_card = PatternQueryCard(self, "reciente", "Moda reciente", "Nombres que comienzan a aparecer como máximo en las últimas N décadas.")
        self.resurgence_card = PatternQueryCard(self, "resurgence", "Resurgimiento", "Nombres que estuvieron de moda, desaparecieron durante M décadas y después regresaron.")

        grid.addWidget(self.persist_card, 0, 0)
        grid.addWidget(self.forgotten_card, 0, 1)
        grid.addWidget(self.recent_card, 1, 0)
        grid.addWidget(self.resurgence_card, 1, 1)

        self.apply_global_gender(self.main_window.global_gender())

    def apply_global_gender(self, gender: str) -> None:
        self.persist_card.apply_gender(gender)
        self.forgotten_card.apply_gender(gender)
        self.recent_card.apply_gender(gender)
        self.resurgence_card.apply_gender(gender)

    def on_view_activated(self) -> None:
        self.persist_card.calculate()
        self.forgotten_card.calculate()
        self.recent_card.calculate()
        self.resurgence_card.calculate()


class TrendsDiversificationView(BaseView):
    # Esta vista presenta en interfaz las tareas 10, 11, 12 y 13 del boletín.
    # Combina comparativas temporales y medida de concentración por década.
    TITLE = "Tendencias y diversificación"
    DESCRIPTION = "Seguimiento de nombres concretos, incrementos entre décadas y concentración de los top N."

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__(main_window)
        self.selected_names: list[tuple[str, str]] = []
        self._build_trends_block()
        self._build_increase_block()
        self._build_diversification_block()
        self.apply_global_gender(self.main_window.global_gender())

    def _build_trends_block(self) -> None:
        card = SectionCard("Tendencia de una lista de nombres", "Añade varios nombres y compara la evolución temporal de su tanto por mil.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.trend_name_combo = QComboBox()
        self.trend_name_combo.setEditable(True)
        self.trend_name_combo.setInsertPolicy(QComboBox.NoInsert)
        self.trend_name_combo.setPlaceholderText("Selecciona o escribe un nombre")
        self.add_name_button = QPushButton("Añadir nombre")
        self.add_name_button.setProperty("kind", "secondary")
        self.add_name_button.clicked.connect(self.add_selected_name)
        self.generate_button = QPushButton("Generar gráfico")
        self.generate_button.setProperty("kind", "primary")
        self.generate_button.clicked.connect(self.generate_trend_chart)
        self.clear_button = QPushButton("Limpiar selección")
        self.clear_button.setProperty("kind", "secondary")
        self.clear_button.clicked.connect(self.clear_selected_names)
        controls.addWidget(wrap_field("Nombre", self.trend_name_combo), 2)
        controls.addWidget(wrap_field("Añadir", self.add_name_button))
        controls.addWidget(wrap_field("Representar", self.generate_button))
        controls.addWidget(wrap_field("Limpiar", self.clear_button))
        controls.addStretch(1)
        card.content_layout.addLayout(controls)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(14)
        self.name_list_widget = QListWidget()
        self.name_list_widget.setMinimumWidth(280)
        content_layout.addWidget(self.name_list_widget, 1)
        self.trend_chart = ChartWidget(340)
        content_layout.addWidget(self.trend_chart, 3)
        card.content_layout.addLayout(content_layout)

        self.trend_status_label = QLabel("Selecciona nombres para ver la tendencia.")
        self.trend_status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.trend_status_label)

    def _build_increase_block(self) -> None:
        card = SectionCard("Top N de nombres con mayor incremento absoluto del tanto por mil", "Se comparan décadas consecutivas y se muestran solo incrementos positivos.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.increase_n_slider = IntegerSlider(1, 50, 10)
        self.increase_gender_combo = create_gender_combo()
        self.increase_run_button = QPushButton("Calcular incrementos")
        self.increase_run_button.setProperty("kind", "primary")
        self.increase_run_button.clicked.connect(self.run_increase_query)
        self.increase_toggle_chart_button = QPushButton("Ocultar gráfico")
        self.increase_toggle_chart_button.setProperty("kind", "secondary")
        self.increase_toggle_chart_button.setCheckable(True)
        self.increase_toggle_chart_button.setChecked(True)
        self.increase_toggle_chart_button.clicked.connect(self.toggle_increase_chart)
        controls.addWidget(wrap_field("N", self.increase_n_slider))
        controls.addWidget(wrap_field("Género", self.increase_gender_combo))
        controls.addWidget(wrap_field("Acción", self.increase_run_button))
        controls.addWidget(wrap_field("Visualización", self.increase_toggle_chart_button))
        controls.addStretch(1)
        card.content_layout.addLayout(controls)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(14)
        self.increase_table_model = SimpleTableModel(
            [
                TableColumn("nombre", "Nombre"),
                TableColumn("genero", "Género"),
                TableColumn("decada_origen", "Desde"),
                TableColumn("decada_destino", "Hasta"),
                TableColumn("incremento_maximo", "Incremento máximo", NumberFormatter.decimal_2, True),
            ]
        )
        self.increase_table = create_table_view(self.increase_table_model)
        self.increase_chart = ChartWidget(320)
        content_layout.addWidget(self.increase_table, 3)
        content_layout.addWidget(self.increase_chart, 2)
        card.content_layout.addLayout(content_layout)

        self.increase_status_label = QLabel("Consulta lista para ejecutarse.")
        self.increase_status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.increase_status_label)

    def _build_diversification_block(self) -> None:
        card = SectionCard("Diversificación por top N", "Para cada década se suma el tanto por mil de los N nombres más comunes. Valores más altos implican menor diversificación.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.diversification_n_slider = IntegerSlider(1, 50, 10)
        self.diversification_gender_combo = create_gender_combo()
        self.diversification_run_button = QPushButton("Calcular diversificación")
        self.diversification_run_button.setProperty("kind", "primary")
        self.diversification_run_button.clicked.connect(self.run_diversification_query)
        controls.addWidget(wrap_field("N", self.diversification_n_slider))
        controls.addWidget(wrap_field("Género", self.diversification_gender_combo))
        controls.addWidget(wrap_field("Acción", self.diversification_run_button))
        controls.addStretch(1)
        card.content_layout.addLayout(controls)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(14)
        self.diversification_table_model = SimpleTableModel(
            [
                TableColumn("decada", "Década"),
                TableColumn("tanto_por_mil", "Suma top N (‰)", NumberFormatter.decimal_2, True),
            ]
        )
        self.diversification_table = create_table_view(self.diversification_table_model)
        self.diversification_chart = ChartWidget(320)
        content_layout.addWidget(self.diversification_table, 2)
        content_layout.addWidget(self.diversification_chart, 3)
        card.content_layout.addLayout(content_layout)

        self.diversification_status_label = QLabel("Listo para representar la concentración por década.")
        self.diversification_status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.diversification_status_label)

    def refresh_name_options(self, gender: str) -> None:
        current_text = self.trend_name_combo.currentText()
        labels = self.analytics.available_name_labels(gender)
        self.trend_name_combo.blockSignals(True)
        self.trend_name_combo.clear()
        self.trend_name_combo.addItems(labels)
        self.trend_name_combo.setCurrentText(current_text)
        self.trend_name_combo.blockSignals(False)

    def add_selected_name(self) -> None:
        selection = self.analytics.resolve_selection(self.trend_name_combo.currentText(), self.main_window.global_gender())
        if selection is None:
            self.trend_status_label.setProperty("role", "statusError")
            self.trend_status_label.setText("Nombre no reconocido. Selecciona uno de la lista o escribe uno válido.")
            self.trend_status_label.style().polish(self.trend_status_label)
            self.set_status("Nombre no reconocido", "error")
            return
        if selection in self.selected_names:
            self.trend_status_label.setProperty("role", "statusWarning")
            self.trend_status_label.setText("Ese nombre ya está en la selección actual.")
            self.trend_status_label.style().polish(self.trend_status_label)
            self.set_status("Ese nombre ya está en la selección actual", "warning")
            return
        self.selected_names.append(selection)
        self.name_list_widget.addItem(QListWidgetItem(f"{self.analytics.name_display(selection[0], selection[1])} · {selection[1]}"))
        self.trend_status_label.setProperty("role", "statusSuccess")
        self.trend_status_label.setText("Nombre añadido correctamente.")
        self.trend_status_label.style().polish(self.trend_status_label)
        self.set_status("Nombre añadido correctamente", "success")

    def generate_trend_chart(self) -> None:
        # Pinta una serie por nombre seleccionado manteniendo una leyenda legible.
        if not self.selected_names:
            self.trend_chart.clear_with_message("Añade al menos un nombre para generar la gráfica")
            self.trend_status_label.setProperty("role", "statusError")
            self.trend_status_label.setText("Añade al menos un nombre para generar la gráfica.")
            self.trend_status_label.style().polish(self.trend_status_label)
            self.set_status("Añade al menos un nombre para generar la gráfica", "error")
            return
        series = self.analytics.trend_series(self.selected_names)
        if not series:
            self.trend_chart.clear_with_message("No hay datos para los nombres seleccionados")
            self.trend_status_label.setProperty("role", "statusWarning")
            self.trend_status_label.setText("No hay resultados con esos filtros.")
            self.trend_status_label.style().polish(self.trend_status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        axis = self.trend_chart.create_axis("Tendencia del tanto por mil")
        indexes = list(range(len(self.analytics.periods)))
        palette_cycle = [Palette.ACENTO, Palette.ACENTO_SECUNDARIO, Palette.AVISO, "#A78BFA", "#F472B6"]
        for series_index, row in enumerate(series):
            color = palette_cycle[series_index % len(palette_cycle)]
            axis.plot(indexes, row["valores"], linewidth=2.6, color=color, marker="o", markersize=4, label=f"{row['nombre']} · {row['genero']}")
        axis.set_xticks(indexes)
        axis.set_xticklabels(self.analytics.periods, rotation=25, ha="right")
        axis.set_ylabel("Tanto por mil")
        legend = axis.legend(frameon=False, loc="upper right")
        for text in legend.get_texts():
            text.set_color(Palette.TEXTO)
        self.trend_chart.finalize()
        self.trend_status_label.setProperty("role", "statusSuccess")
        self.trend_status_label.setText("Consulta ejecutada correctamente.")
        self.trend_status_label.style().polish(self.trend_status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def clear_selected_names(self) -> None:
        self.selected_names.clear()
        self.name_list_widget.clear()
        self.trend_chart.clear_with_message("Selección vacía. Añade nombres para comparar su evolución")
        self.trend_status_label.setProperty("role", "statusInfo")
        self.trend_status_label.setText("Selección limpiada.")
        self.trend_status_label.style().polish(self.trend_status_label)
        self.set_status("Selección limpiada", "info")

    def run_increase_query(self) -> None:
        value = self.increase_n_slider.value()
        rows = self.analytics.top_absolute_per_mille_increase(value, self.increase_gender_combo.currentText())
        self.increase_table_model.set_rows(rows)
        if not rows:
            self.increase_chart.clear_with_message("No hay resultados con esos filtros")
            self.increase_status_label.setProperty("role", "statusWarning")
            self.increase_status_label.setText("No hay resultados con esos filtros.")
            self.increase_status_label.style().polish(self.increase_status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        axis = self.increase_chart.create_axis("Mayor incremento absoluto entre décadas")
        names: list[str] = []
        values: list[float] = []
        for row in rows:
            names.insert(0, row["nombre"])
            values.insert(0, row["incremento_maximo"])
        positions = list(range(len(names)))
        axis.barh(positions, values, color=Palette.ACENTO_SECUNDARIO)
        axis.set_yticks(positions)
        axis.set_yticklabels(names, color=Palette.TEXTO)
        axis.set_xlabel("Incremento de tanto por mil")
        self.increase_chart.finalize()
        self.increase_status_label.setProperty("role", "statusSuccess")
        self.increase_status_label.setText("Consulta ejecutada correctamente.")
        self.increase_status_label.style().polish(self.increase_status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def toggle_increase_chart(self) -> None:
        visible = self.increase_toggle_chart_button.isChecked()
        if visible:
            self.increase_toggle_chart_button.setText("Ocultar gráfico")
        else:
            self.increase_toggle_chart_button.setText("Mostrar gráfico")
        self.increase_chart.setVisible(visible)

    def run_diversification_query(self) -> None:
        value = self.diversification_n_slider.value()
        rows = self.analytics.diversification_top_n(value, self.diversification_gender_combo.currentText())
        self.diversification_table_model.set_rows(rows)
        if not rows:
            self.diversification_chart.clear_with_message("No hay resultados con esos filtros")
            self.diversification_status_label.setProperty("role", "statusWarning")
            self.diversification_status_label.setText("No hay resultados con esos filtros.")
            self.diversification_status_label.style().polish(self.diversification_status_label)
            self.set_status("No hay resultados con esos filtros", "warning")
            return
        axis = self.diversification_chart.create_axis("Representación gráfica de la diversificación")
        indexes = list(range(len(rows)))
        values: list[float] = []
        labels: list[str] = []
        for row in rows:
            values.append(row["tanto_por_mil"])
            labels.append(row["decada"])
        axis.plot(indexes, values, color=Palette.ACENTO, linewidth=2.8)
        axis.fill_between(indexes, values, color=Palette.ACENTO, alpha=0.18)
        axis.set_xticks(indexes)
        axis.set_xticklabels(labels, rotation=25, ha="right")
        axis.set_ylabel("Suma top N (‰)")
        self.diversification_chart.finalize()
        self.diversification_status_label.setProperty("role", "statusSuccess")
        self.diversification_status_label.setText("Consulta ejecutada correctamente.")
        self.diversification_status_label.style().polish(self.diversification_status_label)
        self.set_status("Consulta ejecutada correctamente", "success")

    def seed_default_names(self) -> None:
        if self.selected_names:
            return
        top_rows = self.analytics.top_historical(3, self.main_window.global_gender())
        for row in top_rows:
            selection = self.analytics.resolve_selection(row["nombre"], row["genero"])
            if selection is None:
                continue
            self.selected_names.append(selection)
            self.name_list_widget.addItem(QListWidgetItem(f"{self.analytics.name_display(selection[0], selection[1])} · {selection[1]}"))

    def apply_global_gender(self, gender: str) -> None:
        self.refresh_name_options(gender)
        self.increase_gender_combo.setCurrentText(gender)
        self.diversification_gender_combo.setCurrentText(gender)
        if not self.selected_names:
            self.seed_default_names()
        self.generate_trend_chart()
        self.run_increase_query()
        self.run_diversification_query()

    def on_view_activated(self) -> None:
        self.generate_trend_chart()
        self.run_increase_query()
        self.run_diversification_query()


class DataView(BaseView):
    # Esta vista concentra la representación tabular exportable del dataset histórico.
    TITLE = "Data"
    DESCRIPTION = "Vista matricial del nomenclátor en formato Excel: una fila por nombre y una columna por década."

    def __init__(self, main_window: "MainWindow") -> None:
        super().__init__(main_window)
        self._build_nomenclator_matrix_block()
        self.apply_global_gender(self.main_window.global_gender())

    def _build_nomenclator_matrix_block(self) -> None:
        card = SectionCard("Vista Excel del nomenclátor", "Muestra una fila por nombre, mantiene la columna de género y añade una columna por cada década con la frecuencia absoluta.")
        self.body_layout.addWidget(card)

        controls = QHBoxLayout()
        controls.setSpacing(12)
        self.nomenclator_refresh_button = QPushButton("Actualizar vista")
        self.nomenclator_refresh_button.setProperty("kind", "secondary")
        self.nomenclator_refresh_button.clicked.connect(self.refresh_nomenclator_matrix)
        self.nomenclator_export_button = QPushButton("Exportar Excel")
        self.nomenclator_export_button.setProperty("kind", "primary")
        self.nomenclator_export_button.clicked.connect(self.export_nomenclator_matrix)
        self.nomenclator_count_label = QLabel("0 filas")
        self.nomenclator_count_label.setProperty("role", "cardLabel")
        controls.addWidget(wrap_field("Acción", self.nomenclator_refresh_button))
        controls.addWidget(wrap_field("Excel", self.nomenclator_export_button))
        controls.addStretch(1)
        controls.addWidget(self.nomenclator_count_label)
        card.content_layout.addLayout(controls)

        columns = [TableColumn("nombre", "Nombre"), TableColumn("genero", "Género")]
        for period in self.analytics.periods:
            columns.append(TableColumn(period, period, NumberFormatter.integer, True))
        self.nomenclator_table_model = SimpleTableModel(columns)
        self.nomenclator_table = create_table_view(self.nomenclator_table_model)
        self.nomenclator_table.setMinimumHeight(520)
        card.content_layout.addWidget(self.nomenclator_table)

        self.nomenclator_status_label = QLabel("La vista matricial usa el género global del encabezado.")
        self.nomenclator_status_label.setProperty("role", "statusInfo")
        card.content_layout.addWidget(self.nomenclator_status_label)

    def refresh_nomenclator_matrix(self) -> None:
        rows = self.analytics.nomenclator_matrix_rows(self.main_window.global_gender())
        self.nomenclator_table_model.set_rows(rows)
        self.nomenclator_count_label.setText(f"{len(rows)} filas")
        if not rows:
            self.nomenclator_status_label.setProperty("role", "statusWarning")
            self.nomenclator_status_label.setText("No hay datos para construir la vista matricial con ese género.")
            self.nomenclator_status_label.style().polish(self.nomenclator_status_label)
            self.set_status("No hay datos para construir la vista matricial", "warning")
            return
        gender = self.main_window.global_gender()
        self.nomenclator_status_label.setProperty("role", "statusSuccess")
        self.nomenclator_status_label.setText(f"Vista matricial actualizada correctamente para el género global: {gender}.")
        self.nomenclator_status_label.style().polish(self.nomenclator_status_label)
        self.set_status("Vista matricial del nomenclátor actualizada", "success")

    def export_nomenclator_matrix(self) -> None:
        export_dir = self.main_window.provider.project_root / "exports"
        export_dir.mkdir(exist_ok=True)
        gender_token = normalize_key(self.main_window.global_gender()).replace(" ", "_").lower()
        if gender_token == "":
            gender_token = "todos"
        output_path = export_dir / f"nomenclator_matriz_{gender_token}.xlsx"
        try:
            self.analytics.export_nomenclator_matrix_excel(output_path, self.main_window.global_gender())
        except Exception as error:
            self.nomenclator_status_label.setProperty("role", "statusError")
            self.nomenclator_status_label.setText(f"No se pudo exportar el Excel: {error}")
            self.nomenclator_status_label.style().polish(self.nomenclator_status_label)
            self.set_status("No se pudo exportar el Excel del nomenclátor", "error")
            return
        self.nomenclator_status_label.setProperty("role", "statusSuccess")
        self.nomenclator_status_label.setText(f"Excel generado en {output_path.name}.")
        self.nomenclator_status_label.style().polish(self.nomenclator_status_label)
        self.set_status(f"Excel exportado en {output_path}", "success")

    def apply_global_gender(self, gender: str) -> None:
        self.refresh_nomenclator_matrix()

    def on_view_activated(self) -> None:
        self.refresh_nomenclator_matrix()


class MainWindow(QMainWindow):
    # Orquesta navegación, tema, estado global y ciclo de vida de las vistas.
    SECTIONS = [
        ("data", "Data", DataView),
        ("tops", "Tops y filtros", TopsView),
        ("simples", "Simples / compuestos", SimpleCompoundView),
        ("longitud", "Longitud media", AverageLengthView),
        ("patrones", "Patrones", PatternsView),
        ("tendencias", "Tendencias y diversificación", TrendsDiversificationView),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.provider = DataProvider(Path(__file__).resolve().parents[2])
        self.views: dict[str, BaseView] = {}
        self.current_section = ""
        self.theme_mode = "claro"
        self._configure_window()
        self._build_interface()
        self._create_views()
        self.show_section("data")
        self.set_status(self.provider.source_description, "success")

    def _configure_window(self) -> None:
        self.setWindowTitle("Nombres de pila por décadas en España")
        self.resize(1540, 980)
        self.setMinimumSize(1380, 900)

    def _build_interface(self) -> None:
        central = QWidget()
        central.setObjectName("centralRoot")
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(250)
        root_layout.addWidget(self.sidebar)

        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(20, 18, 20, 10)
        content_layout.setSpacing(16)
        root_layout.addWidget(content_container, 1)

        self.header = HeaderBar("Todos", "Claro")
        self.header.gender_combo.currentTextChanged.connect(self.on_global_gender_changed)
        self.header.theme_combo.currentTextChanged.connect(self.on_theme_changed)
        content_layout.addWidget(self.header)

        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack, 1)
        self.setStatusBar(QStatusBar())

    def _create_views(self) -> None:
        for section_key, section_title, section_class in self.SECTIONS:
            view = section_class(self)
            self.views[section_key] = view
            self.stack.addWidget(view)
            button = self.sidebar.add_section(section_key, section_title)
            button.clicked.connect(self.on_navigation_clicked)

    def on_navigation_clicked(self) -> None:
        sender = self.sender()
        if sender is None:
            return
        section_key = sender.property("sectionKey")
        if not section_key:
            return
        self.show_section(section_key)

    def show_section(self, section_key: str) -> None:
        if section_key not in self.views:
            return
        view = self.views[section_key]
        self.current_section = section_key
        self.stack.setCurrentWidget(view)
        self.sidebar.set_active(section_key)
        self.header.set_section(view.TITLE, view.DESCRIPTION)
        view.apply_global_gender(self.global_gender())
        view.on_view_activated()

    def global_gender(self) -> str:
        return self.header.current_gender()

    def current_theme_mode(self) -> str:
        return self.theme_mode

    def on_global_gender_changed(self, gender: str) -> None:
        if self.current_section and self.current_section in self.views:
            self.views[self.current_section].apply_global_gender(gender)
        self.set_status(f"Género global actualizado a {gender}", "info")

    def on_theme_changed(self, theme_label: str) -> None:
        mode = "oscuro"
        if theme_label == "Claro":
            mode = "claro"
        self.apply_theme(mode)

    def apply_theme(self, mode: str) -> None:
        # Reaplica QSS global y fuerza el refresco visual de la sección activa.
        if mode == self.theme_mode:
            return
        self.theme_mode = mode
        Palette.set_mode(mode)
        application = QApplication.instance()
        if application is not None:
            application.setStyleSheet(build_stylesheet())
        self.sidebar.refresh_theme()
        if self.current_section and self.current_section in self.views:
            self.views[self.current_section].on_view_activated()
        self.set_status(f"Modo {mode} activado", "info")

    def set_status(self, message: str, level: str = "info") -> None:
        color = Palette.TEXTO_SECUNDARIO
        if level == "success":
            color = Palette.ACENTO_SECUNDARIO
        elif level == "warning":
            color = Palette.AVISO
        elif level == "error":
            color = Palette.ERROR
        self.statusBar().setStyleSheet(f"QStatusBar{{background-color:{Palette.FONDO_SECUNDARIO}; color:{color}; border-top:1px solid {Palette.BORDE};}}")
        self.statusBar().showMessage(message)


def run_pyside_app() -> None:
    # Punto de entrada real de la aplicación de escritorio.
    application = QApplication(sys.argv)
    application.setStyle("Fusion")
    application.setStyleSheet(build_stylesheet())
    application.setFont(QFont("Segoe UI", 10))
    window = MainWindow()
    window.show()
    sys.exit(application.exec())


if __name__ == "__main__":
    run_pyside_app()
