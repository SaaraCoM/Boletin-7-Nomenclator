from __future__ import annotations

from pathlib import Path

import customtkinter as ctk

from .componentes import HeaderBar, Sidebar, StatusBar
from .dialogos import ConfirmDialog, ExportDialog, FiltersDialog, NombreDetailDialog, ToastPopup
from .estilos import COLORES, configurar_tema, estilizar_treeview
from .vistas import (
    ComparativasView,
    DashboardView,
    DatosView,
    DiversificacionView,
    ExportView,
    PatronesView,
    RankingsView,
    TendenciasView,
)


class NomenclatorAnalyticsApp(ctk.CTk):
    def __init__(self, factory, ruta_excel: str | None) -> None:
        configurar_tema()
        super().__init__()
        self.factory = factory
        self.ruta_excel = ruta_excel
        self.nomenclator, self.fuente_datos = self.factory.crear_nomenclator(ruta_excel)
        self.title("Nomenclator Analytics")
        self.geometry("1480x940")
        self.minsize(1400, 900)
        self.configure(fg_color=COLORES["fondo"])
        estilizar_treeview(self)

        self.filtros = {
            "genero": "Todos",
            "periodo": "Todos",
            "busqueda": "",
            "minimo_periodos": 0,
            "solo_compuestos": False,
        }
        self.current_view_name = "Resumen"
        self.pending_comparison: list[tuple[str, str]] = []
        self.pending_trends: list[tuple[str, str]] = []

        self._crear_layout()
        self._crear_vistas()
        self.show_view("Resumen")
        self.mostrar_estado(f"Datos cargados correctamente · {self.fuente_datos}", COLORES["exito"])

    def _crear_layout(self) -> None:
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.sidebar = Sidebar(self, self.show_view, self.abrir_exportacion)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")

        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, padx=18, pady=(18, 10), sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        self.header = HeaderBar(
            self.main_frame,
            self.nomenclator.periodos,
            self.recargar_datos,
            self.abrir_filtros,
            self.aplicar_filtros_header,
        )
        self.header.grid(row=0, column=0, sticky="ew")

        self.content = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.content.grid(row=1, column=0, pady=(14, 0), sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        self.status = StatusBar(self)
        self.status.grid(row=1, column=1, padx=18, pady=(0, 18), sticky="ew")

    def _crear_vistas(self) -> None:
        self.views = {
            "Resumen": DashboardView(self.content, self),
            "Rankings": RankingsView(self.content, self),
            "Tendencias": TendenciasView(self.content, self),
            "Comparativas": ComparativasView(self.content, self),
            "Patrones": PatronesView(self.content, self),
            "Diversificación": DiversificacionView(self.content, self),
            "Datos": DatosView(self.content, self),
            "Exportación": ExportView(self.content, self),
        }
        for view in self.views.values():
            view.grid(row=0, column=0, sticky="nsew")
            view.grid_remove()

    def show_view(self, section: str) -> None:
        if self.current_view_name in self.views:
            self.views[self.current_view_name].grid_remove()

        self.current_view_name = section
        self.sidebar.set_active(section)
        vista = self.views[section]
        self.header.set_title(vista.TITLE, vista.SUBTITLE)
        vista.grid()
        self._aplicar_selecciones_pendientes(section)
        vista.refresh()

    def _aplicar_selecciones_pendientes(self, section: str) -> None:
        if section == "Comparativas" and self.pending_comparison:
            vista = self.views["Comparativas"]
            vista.selector.set_selection(self.pending_comparison)
            self.pending_comparison = []
        if section == "Tendencias" and self.pending_trends:
            vista = self.views["Tendencias"]
            vista.selector.set_selection(self.pending_trends)
            self.pending_trends = []

    def aplicar_filtros_header(self) -> None:
        filtros_header = self.header.get_filters()
        self.filtros["genero"] = filtros_header["genero"]
        self.filtros["periodo"] = filtros_header["periodo"]
        self.filtros["busqueda"] = filtros_header["busqueda"]
        self.views[self.current_view_name].refresh()
        self.mostrar_estado("Filtros aplicados.", COLORES["acento_secundario"])

    def abrir_filtros(self) -> None:
        FiltersDialog(self, self.filtros, self.aplicar_filtros_avanzados)

    def aplicar_filtros_avanzados(self, nuevos_filtros: dict) -> None:
        self.filtros["minimo_periodos"] = nuevos_filtros["minimo_periodos"]
        self.filtros["solo_compuestos"] = nuevos_filtros["solo_compuestos"]
        self.views[self.current_view_name].refresh()
        self.mostrar_estado("Filtros avanzados actualizados.", COLORES["exito"])

    def obtener_nombres_filtrados(self):
        return self.nomenclator.filtrar_nombres(
            genero=self.filtros["genero"],
            periodo=self.filtros["periodo"],
            texto_busqueda=self.filtros["busqueda"],
            minimo_periodos=self.filtros["minimo_periodos"],
            solo_compuestos=self.filtros["solo_compuestos"],
        )

    def recargar_datos(self) -> None:
        self.nomenclator, self.fuente_datos = self.factory.crear_nomenclator(self.ruta_excel)
        self.views[self.current_view_name].refresh()
        self.mostrar_estado(f"Datos recargados · {self.fuente_datos}", COLORES["exito"])

    def mostrar_estado(self, texto: str, color: str | None = None) -> None:
        self.status.set_message(texto, color)

    def mostrar_toast(self, mensaje: str, tipo: str = "info") -> None:
        color = COLORES["acento_secundario"]
        if tipo == "error":
            color = COLORES["error"]
        if tipo == "exito":
            color = COLORES["exito"]
        ToastPopup(self, mensaje, color)

    def abrir_detalle_nombre(self, texto: str, genero: str) -> None:
        nombre = self.nomenclator.obtener_nombre(texto, genero)
        if nombre is None:
            self.mostrar_toast("No se ha encontrado el nombre solicitado.", "error")
            return
        resumen = self.nomenclator.resumen_nombre(nombre)
        tendencia = self.nomenclator.graficar_tendencia([(nombre.texto, nombre.genero)], "tanto_por_mil")
        NombreDetailDialog(self, resumen, tendencia, self.preparar_comparacion, self.exportar_nombre)

    def preparar_comparacion(self, texto: str, genero: str) -> None:
        self.pending_comparison = [(texto, genero)]
        self.show_view("Comparativas")
        self.views["Comparativas"].refresh()

    def exportar_nombre(self, texto: str, genero: str) -> None:
        nombre = self.nomenclator.obtener_nombre(texto, genero)
        if nombre is None:
            return
        self.exportar_lista_nombres([nombre])

    def abrir_exportacion(self) -> None:
        ExportDialog(self, self.solicitar_confirmacion_exportacion)

    def solicitar_confirmacion_exportacion(self, opciones: dict) -> None:
        tipo = opciones["tipo"]
        ruta = opciones["ruta"]

        def ejecutar():
            self.ejecutar_exportacion(tipo, ruta)

        ConfirmDialog(
            self,
            "Confirmar exportación",
            f"Se exportará '{tipo}' en:\n{ruta}",
            ejecutar,
        )

    def ejecutar_exportacion(self, tipo: str, ruta: str, nombres_personalizados=None) -> None:
        ruta_destino = Path(ruta)
        ruta_destino.parent.mkdir(parents=True, exist_ok=True)
        nombres = self.resolver_exportacion(tipo, nombres_personalizados)
        self.nomenclator.exportar_excel(str(ruta_destino), nombres)
        self.mostrar_estado(f"Exportación completada: {ruta_destino.name}", COLORES["exito"])
        self.mostrar_toast("Exportación completada", "exito")

    def resolver_exportacion(self, tipo: str, nombres_personalizados=None):
        if nombres_personalizados is not None:
            return nombres_personalizados
        if tipo == "Selección filtrada":
            return self.obtener_nombres_filtrados()
        if tipo == "Top 20 histórico":
            return self.nomenclator.top_n_nombres(20, genero=self.filtros["genero"])
        return self.nomenclator.lista_nombres()

    def exportar_lista_nombres(self, nombres) -> None:
        ruta_base = Path.cwd() / "exports"
        ruta_base.mkdir(exist_ok=True)
        ruta = ruta_base / "seleccion_nombres.xlsx"

        def ejecutar():
            self.ejecutar_exportacion("Selección personalizada", str(ruta), nombres)

        ConfirmDialog(
            self,
            "Confirmar exportación",
            f"Se exportará la selección actual en:\n{ruta}",
            ejecutar,
        )

    def exportar_rapido(self, tipo: str) -> None:
        ruta_base = Path.cwd() / "exports"
        ruta_base.mkdir(exist_ok=True)
        nombre_archivo = "dataset_completo.xlsx"
        if tipo == "Selección filtrada":
            nombre_archivo = "seleccion_filtrada.xlsx"
        ruta = ruta_base / nombre_archivo

        def ejecutar():
            self.ejecutar_exportacion(tipo, str(ruta))

        ConfirmDialog(
            self,
            "Confirmar exportación",
            f"Se generará el archivo:\n{ruta}",
            ejecutar,
        )

    def obtener_mayor_incremento(self, nombre) -> float:
        maximo = 0.0
        for indice in range(len(self.nomenclator.periodos) - 1):
            periodo_actual = self.nomenclator.periodos[indice]
            periodo_siguiente = self.nomenclator.periodos[indice + 1]
            registro_actual = nombre.registro_en(periodo_actual)
            registro_siguiente = nombre.registro_en(periodo_siguiente)
            if registro_actual is None or registro_siguiente is None:
                continue
            incremento = registro_siguiente.frecuencia - registro_actual.frecuencia
            if incremento > maximo:
                maximo = float(incremento)
        return maximo
