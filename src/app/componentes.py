from __future__ import annotations

import tkinter as tk
from functools import partial
from tkinter import ttk

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .estilos import COLORES, FUENTES, crear_frame_tarjeta


class Sidebar(ctk.CTkFrame):
    def __init__(self, master, on_navigate, on_exportar) -> None:
        super().__init__(
            master,
            width=260,
            corner_radius=0,
            fg_color=COLORES["fondo_secundario"],
            border_width=0,
        )
        self.grid_rowconfigure(10, weight=1)
        self.on_navigate = on_navigate
        self.on_exportar = on_exportar
        self.botones: dict[str, ctk.CTkButton] = {}
        self._crear_ui()

    def _crear_ui(self) -> None:
        titulo = ctk.CTkLabel(
            self,
            text="Nomenclator Analytics",
            font=FUENTES["titulo_app"],
            text_color=COLORES["texto"],
        )
        titulo.grid(row=0, column=0, padx=22, pady=(24, 4), sticky="w")

        subtitulo = ctk.CTkLabel(
            self,
            text="Análisis histórico de nombres",
            font=FUENTES["subtitulo"],
            text_color=COLORES["texto_secundario"],
        )
        subtitulo.grid(row=1, column=0, padx=22, pady=(0, 22), sticky="w")

        secciones = [
            "Resumen",
            "Rankings",
            "Tendencias",
            "Comparativas",
            "Patrones",
            "Diversificación",
            "Datos",
            "Exportación",
        ]

        fila = 2
        for seccion in secciones:
            boton = ctk.CTkButton(
                self,
                text=seccion,
                command=partial(self.on_navigate, seccion),
                height=46,
                corner_radius=14,
                fg_color=COLORES["tarjeta"],
                hover_color=COLORES["tarjeta_elevada"],
                text_color=COLORES["texto"],
                anchor="w",
                font=FUENTES["boton"],
            )
            boton.grid(row=fila, column=0, padx=18, pady=6, sticky="ew")
            self.botones[seccion] = boton
            fila += 1

        boton_exportar = ctk.CTkButton(
            self,
            text="Exportar ahora",
            command=self.on_exportar,
            height=48,
            corner_radius=16,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
            font=FUENTES["boton"],
        )
        boton_exportar.grid(row=11, column=0, padx=18, pady=18, sticky="ew")

    def set_active(self, section: str) -> None:
        for nombre, boton in self.botones.items():
            if nombre == section:
                boton.configure(
                    fg_color=COLORES["acento_secundario"],
                    text_color=COLORES["fondo"],
                )
            else:
                boton.configure(
                    fg_color=COLORES["tarjeta"],
                    text_color=COLORES["texto"],
                )


class HeaderBar(ctk.CTkFrame):
    def __init__(self, master, periodos: list[str], on_refresh, on_filters, on_apply_filters) -> None:
        super().__init__(
            master,
            fg_color=COLORES["fondo_secundario"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
            height=120,
        )
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.on_refresh = on_refresh
        self.on_filters = on_filters
        self.on_apply_filters = on_apply_filters

        self.genero_var = ctk.StringVar(value="Todos")
        self.periodo_var = ctk.StringVar(value="Todos")
        self.busqueda_var = ctk.StringVar()

        self.titulo_label = None
        self.subtitulo_label = None

        self._crear_ui(periodos)

    def _crear_ui(self, periodos: list[str]) -> None:
        frame_texto = ctk.CTkFrame(self, fg_color="transparent")
        frame_texto.grid(row=0, column=0, padx=22, pady=18, sticky="nsew")
        frame_texto.grid_columnconfigure(0, weight=1)

        self.titulo_label = ctk.CTkLabel(
            frame_texto,
            text="Resumen",
            font=FUENTES["titulo_vista"],
            text_color=COLORES["texto"],
        )
        self.titulo_label.grid(row=0, column=0, sticky="w")

        self.subtitulo_label = ctk.CTkLabel(
            frame_texto,
            text="Lectura sintética del nomenclátor histórico.",
            font=FUENTES["subtitulo"],
            text_color=COLORES["texto_secundario"],
        )
        self.subtitulo_label.grid(row=1, column=0, pady=(6, 0), sticky="w")

        frame_controles = ctk.CTkFrame(self, fg_color="transparent")
        frame_controles.grid(row=0, column=1, padx=18, pady=16, sticky="e")

        genero = ctk.CTkOptionMenu(
            frame_controles,
            values=["Todos", "Hombre", "Mujer"],
            variable=self.genero_var,
            command=self._handle_option_change,
            fg_color=COLORES["tarjeta"],
            button_color=COLORES["tarjeta_elevada"],
            button_hover_color=COLORES["acento"],
            dropdown_fg_color=COLORES["tarjeta"],
            text_color=COLORES["texto"],
            width=130,
        )
        genero.grid(row=0, column=0, padx=6, pady=6)

        periodos_menu = ["Todos"]
        for periodo in periodos:
            periodos_menu.append(periodo)

        selector_periodo = ctk.CTkOptionMenu(
            frame_controles,
            values=periodos_menu,
            variable=self.periodo_var,
            command=self._handle_option_change,
            fg_color=COLORES["tarjeta"],
            button_color=COLORES["tarjeta_elevada"],
            button_hover_color=COLORES["acento"],
            dropdown_fg_color=COLORES["tarjeta"],
            text_color=COLORES["texto"],
            width=170,
        )
        selector_periodo.grid(row=0, column=1, padx=6, pady=6)

        entrada_busqueda = ctk.CTkEntry(
            frame_controles,
            width=190,
            textvariable=self.busqueda_var,
            placeholder_text="Buscar nombre...",
            fg_color=COLORES["tarjeta"],
            border_color=COLORES["borde"],
            text_color=COLORES["texto"],
        )
        entrada_busqueda.grid(row=0, column=2, padx=6, pady=6)
        entrada_busqueda.bind("<Return>", self._handle_entry_return)

        boton_refrescar = ctk.CTkButton(
            frame_controles,
            text="Refrescar",
            command=self.on_refresh,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento"],
            text_color=COLORES["texto"],
            width=110,
        )
        boton_refrescar.grid(row=0, column=3, padx=6, pady=6)

        boton_filtros = ctk.CTkButton(
            frame_controles,
            text="Filtros avanzados",
            command=self.on_filters,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["texto"],
            width=150,
        )
        boton_filtros.grid(row=0, column=4, padx=6, pady=6)

    def set_title(self, titulo: str, subtitulo: str) -> None:
        self.titulo_label.configure(text=titulo)
        self.subtitulo_label.configure(text=subtitulo)

    def _handle_option_change(self, _valor: str) -> None:
        self.on_apply_filters()

    def _handle_entry_return(self, _evento) -> None:
        self.on_apply_filters()

    def get_filters(self) -> dict:
        return {
            "genero": self.genero_var.get(),
            "periodo": self.periodo_var.get(),
            "busqueda": self.busqueda_var.get(),
        }

    def set_filters(self, genero: str, periodo: str, busqueda: str) -> None:
        self.genero_var.set(genero)
        self.periodo_var.set(periodo)
        self.busqueda_var.set(busqueda)


class StatusBar(ctk.CTkFrame):
    def __init__(self, master) -> None:
        super().__init__(
            master,
            fg_color=COLORES["fondo_secundario"],
            corner_radius=16,
            border_color=COLORES["borde"],
            border_width=1,
            height=36,
        )
        self.grid_columnconfigure(0, weight=1)
        self.label = ctk.CTkLabel(
            self,
            text="Aplicación lista.",
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["texto_secundario"],
            anchor="w",
        )
        self.label.grid(row=0, column=0, padx=14, pady=8, sticky="ew")

    def set_message(self, text: str, color: str | None = None) -> None:
        self.label.configure(text=text, text_color=color or COLORES["texto_secundario"])


class KpiCard(ctk.CTkFrame):
    def __init__(self, master, titulo: str) -> None:
        super().__init__(
            master,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        self.grid_columnconfigure(0, weight=1)

        self.titulo = ctk.CTkLabel(
            self,
            text=titulo,
            font=FUENTES["kpi_titulo"],
            text_color=COLORES["texto_secundario"],
            anchor="w",
        )
        self.titulo.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")

        self.valor = ctk.CTkLabel(
            self,
            text="--",
            font=FUENTES["kpi_numero"],
            text_color=COLORES["texto"],
            anchor="w",
        )
        self.valor.grid(row=1, column=0, padx=16, sticky="ew")

        self.descripcion = ctk.CTkLabel(
            self,
            text="",
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["acento_secundario"],
            anchor="w",
        )
        self.descripcion.grid(row=2, column=0, padx=16, pady=(6, 14), sticky="ew")

    def update_content(self, valor: str, descripcion: str = "") -> None:
        self.valor.configure(text=valor)
        self.descripcion.configure(text=descripcion)


class ChartFrame(ctk.CTkFrame):
    COLORES_SERIES = [
        "#5BC0BE",
        "#8FD8FF",
        "#7ED6A5",
        "#F2C97D",
        "#F28C8C",
        "#7FB3D5",
        "#C39BD3",
    ]

    def __init__(self, master, titulo: str = "Gráfico") -> None:
        super().__init__(
            master,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.label_titulo = ctk.CTkLabel(
            self,
            text=titulo,
            font=("Segoe UI Semibold", 14),
            text_color=COLORES["texto"],
        )
        self.label_titulo.grid(row=0, column=0, padx=16, pady=(12, 0), sticky="w")

        self.figure = Figure(figsize=(6, 3.8), dpi=100, facecolor=COLORES["tarjeta"])
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        widget = self.canvas.get_tk_widget()
        widget.configure(background=COLORES["tarjeta"], highlightthickness=0)
        widget.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
        self._estilizar_ejes()

    def _estilizar_ejes(self) -> None:
        self.ax.set_facecolor(COLORES["tarjeta"])
        self.ax.tick_params(axis="x", colors=COLORES["texto_secundario"], labelsize=9)
        self.ax.tick_params(axis="y", colors=COLORES["texto_secundario"], labelsize=9)
        for spine in self.ax.spines.values():
            spine.set_color(COLORES["borde"])
        self.ax.grid(True, color=COLORES["borde"], alpha=0.35, linestyle="--", linewidth=0.7)

    def clear(self, titulo: str | None = None) -> None:
        self.ax.clear()
        if titulo is not None:
            self.label_titulo.configure(text=titulo)
        self._estilizar_ejes()
        self.canvas.draw_idle()

    def show_empty(self, mensaje: str, titulo: str | None = None) -> None:
        self.clear(titulo)
        self.ax.text(
            0.5,
            0.5,
            mensaje,
            color=COLORES["texto_secundario"],
            ha="center",
            va="center",
            fontsize=12,
            transform=self.ax.transAxes,
        )
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.canvas.draw_idle()

    def plot_line(self, x_labels: list[str], series: list[dict], ylabel: str, titulo: str | None = None) -> None:
        self.clear(titulo)
        if not series:
            self.show_empty("No hay series disponibles para representar.", titulo)
            return

        for indice, serie in enumerate(series):
            color = self.COLORES_SERIES[indice % len(self.COLORES_SERIES)]
            valores = serie["valores"]
            self.ax.plot(
                x_labels,
                valores,
                marker="o",
                linewidth=2.4,
                color=color,
                label=serie["etiqueta"],
            )
        self.ax.set_ylabel(ylabel, color=COLORES["texto_secundario"])
        self.ax.legend(facecolor=COLORES["tarjeta_elevada"], edgecolor=COLORES["borde"], labelcolor=COLORES["texto"])
        self.ax.tick_params(axis="x", rotation=25)
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def plot_barh(self, labels: list[str], values: list[float], titulo: str | None = None, color: str | None = None) -> None:
        self.clear(titulo)
        if not labels:
            self.show_empty("No hay datos para construir el ranking.", titulo)
            return
        color_barra = color or COLORES["acento"]
        self.ax.barh(labels, values, color=color_barra, alpha=0.9)
        self.ax.invert_yaxis()
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def plot_grouped_bar(self, x_labels: list[str], grupos: list[dict], titulo: str | None = None) -> None:
        self.clear(titulo)
        if not grupos:
            self.show_empty("No hay grupos para comparar.", titulo)
            return

        posiciones = list(range(len(x_labels)))
        ancho = 0.38
        for indice, grupo in enumerate(grupos):
            desplazamiento = -ancho / 2 if indice == 0 else ancho / 2
            posiciones_grupo: list[float] = []
            for posicion in posiciones:
                posiciones_grupo.append(posicion + desplazamiento)
            color = self.COLORES_SERIES[indice % len(self.COLORES_SERIES)]
            self.ax.bar(posiciones_grupo, grupo["valores"], width=ancho, label=grupo["etiqueta"], color=color, alpha=0.85)

        self.ax.set_xticks(posiciones)
        self.ax.set_xticklabels(x_labels, rotation=20, ha="right")
        self.ax.legend(facecolor=COLORES["tarjeta_elevada"], edgecolor=COLORES["borde"], labelcolor=COLORES["texto"])
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def plot_area(self, x_labels: list[str], values: list[float], titulo: str | None = None) -> None:
        self.clear(titulo)
        if not values:
            self.show_empty("No hay datos de concentración disponibles.", titulo)
            return
        self.ax.plot(x_labels, values, color=COLORES["acento_secundario"], linewidth=2.6)
        self.ax.fill_between(x_labels, values, color=COLORES["acento"], alpha=0.25)
        self.ax.tick_params(axis="x", rotation=25)
        self.figure.tight_layout()
        self.canvas.draw_idle()


class DataTableFrame(ctk.CTkFrame):
    def __init__(self, master, columns: list[str], on_double_click=None) -> None:
        super().__init__(
            master,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.columns = columns
        self.sort_reverse = False
        self._crear_ui(on_double_click)

    def _crear_ui(self, on_double_click) -> None:
        container = tk.Frame(self, bg=COLORES["tarjeta"], highlightthickness=0)
        container.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(container, columns=self.columns, show="headings", style="Dashboard.Treeview")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scroll_y = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x = ttk.Scrollbar(container, orient="horizontal", command=self.tree.xview)
        scroll_x.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        for column in self.columns:
            self.tree.heading(column, text=column, command=partial(self.ordenar_por, column))
            self.tree.column(column, width=140, anchor="w")

        if on_double_click is not None:
            self.tree.bind("<Double-1>", on_double_click)

    def set_rows(self, rows: list[list | tuple]) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            self.tree.insert("", "end", values=row)

    def get_selected_row(self) -> tuple | None:
        seleccion = self.tree.selection()
        if not seleccion:
            return None
        return tuple(self.tree.item(seleccion[0], "values"))

    def ordenar_por(self, column_name: str) -> None:
        children = list(self.tree.get_children())
        valores: list[tuple] = []
        for item in children:
            fila = self.tree.item(item, "values")
            indice = self.columns.index(column_name)
            valor = fila[indice]
            valores.append((valor, item))

        def clave_ordenacion(item):
            valor = item[0]
            try:
                return float(str(valor).replace(",", "."))
            except ValueError:
                return str(valor)

        valores.sort(key=clave_ordenacion, reverse=self.sort_reverse)
        self.sort_reverse = not self.sort_reverse
        for posicion, (_valor, item) in enumerate(valores):
            self.tree.move(item, "", posicion)


class SectionCard(ctk.CTkFrame):
    def __init__(self, master, titulo: str, subtitulo: str = "") -> None:
        super().__init__(
            master,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        self.grid_columnconfigure(0, weight=1)
        self.title_label = ctk.CTkLabel(
            self,
            text=titulo,
            font=("Segoe UI Semibold", 14),
            text_color=COLORES["texto"],
            anchor="w",
        )
        self.title_label.grid(row=0, column=0, padx=16, pady=(14, 4), sticky="ew")

        self.subtitle_label = ctk.CTkLabel(
            self,
            text=subtitulo,
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["texto_secundario"],
            anchor="w",
            justify="left",
        )
        self.subtitle_label.grid(row=1, column=0, padx=16, pady=(0, 12), sticky="ew")


def crear_chip(master, texto: str, color: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        master,
        text=texto,
        fg_color=color,
        corner_radius=12,
        text_color=COLORES["fondo"],
        font=("Segoe UI Semibold", 11),
        padx=10,
        pady=4,
    )
