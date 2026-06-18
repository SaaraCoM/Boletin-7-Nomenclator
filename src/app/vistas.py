from __future__ import annotations

import tkinter as tk
from functools import partial

import customtkinter as ctk

from .componentes import ChartFrame, DataTableFrame, KpiCard, SectionCard, crear_chip
from .estilos import COLORES, FUENTES


class BaseView(ctk.CTkFrame):
    TITLE = ""
    SUBTITLE = ""

    def __init__(self, master, controller) -> None:
        super().__init__(master, fg_color="transparent")
        self.controller = controller

    def refresh(self) -> None:
        raise NotImplementedError


class MultiNameSelector(ctk.CTkFrame):
    def __init__(self, master, controller, title: str) -> None:
        super().__init__(
            master,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        self.controller = controller
        self.title = title
        self.search_var = ctk.StringVar()
        self.current_items: list[tuple[str, str]] = []
        self._crear_ui()

    def _crear_ui(self) -> None:
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            self,
            text=self.title,
            font=("Segoe UI Semibold", 14),
            text_color=COLORES["texto"],
        ).grid(row=0, column=0, padx=16, pady=(14, 8), sticky="w")

        entry = ctk.CTkEntry(
            self,
            textvariable=self.search_var,
            placeholder_text="Filtrar nombres visibles...",
            fg_color=COLORES["tarjeta_elevada"],
            border_color=COLORES["borde"],
            text_color=COLORES["texto"],
        )
        entry.grid(row=1, column=0, padx=16, pady=(0, 10), sticky="ew")
        entry.bind("<KeyRelease>", self._handle_key_release)

        info = ctk.CTkLabel(
            self,
            text="Usa Ctrl o Shift para selección múltiple.",
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["texto_secundario"],
        )
        info.grid(row=2, column=0, padx=16, pady=(0, 8), sticky="w")

        frame_lista = tk.Frame(self, bg=COLORES["tarjeta"], highlightthickness=0)
        frame_lista.grid(row=3, column=0, padx=14, pady=(0, 14), sticky="nsew")
        frame_lista.grid_rowconfigure(0, weight=1)
        frame_lista.grid_columnconfigure(0, weight=1)

        self.listbox = tk.Listbox(
            frame_lista,
            selectmode=tk.EXTENDED,
            bg=COLORES["tarjeta_elevada"],
            fg=COLORES["texto"],
            highlightthickness=0,
            borderwidth=0,
            relief="flat",
            selectbackground=COLORES["acento"],
            selectforeground=COLORES["fondo"],
            font=("Segoe UI", 11),
        )
        self.listbox.grid(row=0, column=0, sticky="nsew")

        scroll = tk.Scrollbar(frame_lista, command=self.listbox.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.listbox.configure(yscrollcommand=scroll.set)

    def refresh_options(self) -> None:
        seleccion_actual = self.get_selected()
        texto = self.search_var.get().strip().upper()
        self.current_items = []
        self.listbox.delete(0, tk.END)

        for nombre in self.controller.obtener_nombres_filtrados():
            etiqueta = f"{nombre.texto} · {nombre.genero}"
            if texto and texto not in etiqueta.upper():
                continue
            self.current_items.append((nombre.texto, nombre.genero))
            self.listbox.insert(tk.END, etiqueta)

        for indice, item in enumerate(self.current_items):
            if item in seleccion_actual:
                self.listbox.selection_set(indice)

    def _handle_key_release(self, _evento) -> None:
        self.refresh_options()

    def get_selected(self) -> list[tuple[str, str]]:
        seleccion = self.listbox.curselection()
        resultados: list[tuple[str, str]] = []
        for indice in seleccion:
            if 0 <= indice < len(self.current_items):
                resultados.append(self.current_items[indice])
        return resultados

    def set_selection(self, nombres: list[tuple[str, str]]) -> None:
        self.refresh_options()
        for indice, item in enumerate(self.current_items):
            if item in nombres:
                self.listbox.selection_set(indice)


class DashboardView(BaseView):
    TITLE = "Resumen"
    SUBTITLE = "Lectura sintética del comportamiento histórico por género, periodo y patrón."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        for columna in range(4):
            self.grid_columnconfigure(columna, weight=1)

        self.kpi_nombre = KpiCard(self, "Nombre más frecuente")
        self.kpi_nombre.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        self.kpi_frecuencia = KpiCard(self, "Frecuencia acumulada")
        self.kpi_frecuencia.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        self.kpi_inicial = KpiCard(self, "Inicial dominante")
        self.kpi_inicial.grid(row=0, column=2, padx=6, pady=6, sticky="nsew")
        self.kpi_longitud = KpiCard(self, "Longitud media")
        self.kpi_longitud.grid(row=0, column=3, padx=6, pady=6, sticky="nsew")

        self.chart = ChartFrame(self, "Tendencia de nombres destacados")
        self.chart.grid(row=1, column=0, columnspan=3, padx=6, pady=6, sticky="nsew")

        lateral = ctk.CTkFrame(self, fg_color="transparent")
        lateral.grid(row=1, column=3, padx=6, pady=6, sticky="nsew")
        lateral.grid_rowconfigure(0, weight=1)
        lateral.grid_rowconfigure(1, weight=1)
        lateral.grid_rowconfigure(2, weight=1)
        lateral.grid_columnconfigure(0, weight=1)

        self.widget_top = SectionCard(lateral, "Top N histórico", "Selección rápida de nombres dominantes.")
        self.widget_top.grid(row=0, column=0, pady=(0, 6), sticky="nsew")
        self.top_text = ctk.CTkTextbox(self.widget_top, height=120, fg_color=COLORES["tarjeta_elevada"], border_width=0)
        self.top_text.grid(row=2, column=0, padx=14, pady=(0, 12), sticky="nsew")

        self.widget_simples = SectionCard(lateral, "Simples vs compuestos", "Peso relativo del último periodo visible.")
        self.widget_simples.grid(row=1, column=0, pady=6, sticky="nsew")
        self.simples_label = ctk.CTkLabel(self.widget_simples, text="", justify="left", text_color=COLORES["texto"])
        self.simples_label.grid(row=2, column=0, padx=14, pady=(0, 14), sticky="w")

        self.widget_patrones = SectionCard(lateral, "Patrones y avisos", "Persistencias, resurgimientos y señales recientes.")
        self.widget_patrones.grid(row=2, column=0, pady=(6, 0), sticky="nsew")
        self.patrones_label = ctk.CTkLabel(self.widget_patrones, text="", justify="left", text_color=COLORES["texto"])
        self.patrones_label.grid(row=2, column=0, padx=14, pady=(0, 14), sticky="w")

        self.table = DataTableFrame(
            self,
            ["Nombre", "Género", "Frecuencia acumulada", "Periodos", "Pico por 1.000", "Patrón"],
            on_double_click=self._abrir_detalle,
        )
        self.table.grid(row=2, column=0, columnspan=3, padx=6, pady=6, sticky="nsew")

        self.widget_iniciales = SectionCard(self, "Inicial dominante por periodo", "Lectura rápida de cambios de preferencia.")
        self.widget_iniciales.grid(row=2, column=3, padx=6, pady=6, sticky="nsew")
        self.iniciales_text = ctk.CTkTextbox(self.widget_iniciales, fg_color=COLORES["tarjeta_elevada"], border_width=0)
        self.iniciales_text.grid(row=2, column=0, padx=14, pady=(0, 12), sticky="nsew")

    def refresh(self) -> None:
        nomenclator = self.controller.nomenclator
        genero = self.controller.filtros["genero"]
        periodo_actual = self.controller.filtros["periodo"]
        nombres = self.controller.obtener_nombres_filtrados()

        if not nombres:
            self.chart.show_empty("No hay datos con los filtros actuales.", "Tendencia de nombres destacados")
            self.table.set_rows([])
            self.kpi_nombre.update_content("--", "Sin datos")
            self.kpi_frecuencia.update_content("0", "Sin registros visibles")
            self.kpi_inicial.update_content("--", "Sin inicial dominante")
            self.kpi_longitud.update_content("--", "Sin longitud calculable")
            self.top_text.delete("1.0", tk.END)
            self.simples_label.configure(text="No hay resultados visibles.")
            self.patrones_label.configure(text="No hay patrones disponibles.")
            self.iniciales_text.delete("1.0", tk.END)
            return

        nombre_top = self._obtener_top_visible(nombres)
        frecuencia_total = 0
        for nombre in nombres:
            frecuencia_total += self._frecuencia_visible(nombre, periodo_actual)

        iniciales = self._acumulado_inicial_visible(nombres, periodo_actual)
        inicial_dominante = "--"
        valor_inicial = 0
        for letra, valor in iniciales.items():
            inicial_dominante = letra
            valor_inicial = valor
            break

        media_longitud = self._longitud_media_visible(nombres, periodo_actual)

        descripcion_nombre = f"{nombre_top.genero} · {nombre_top.num_periodos} periodos" if nombre_top else "Sin dato"
        self.kpi_nombre.update_content(nombre_top.texto if nombre_top else "--", descripcion_nombre)
        self.kpi_frecuencia.update_content(str(frecuencia_total), f"{len(nombres)} nombres visibles")
        self.kpi_inicial.update_content(inicial_dominante, f"{valor_inicial} menciones acumuladas")
        self.kpi_longitud.update_content(f"{media_longitud:.2f}", "Promedio ponderado por frecuencia")

        top_para_linea = self._ordenar_por_frecuencia_visible(nombres)
        seleccion: list[tuple[str, str]] = []
        for nombre in top_para_linea[:4]:
            seleccion.append((nombre.texto, nombre.genero))
        if not seleccion:
            for nombre in nombres[:4]:
                seleccion.append((nombre.texto, nombre.genero))

        tendencia = nomenclator.graficar_tendencia(seleccion, "tanto_por_mil")
        series = []
        for serie in tendencia["series"]:
            series.append({"etiqueta": f"{serie['nombre']} ({serie['genero']})", "valores": serie["valores"]})
        self.chart.plot_line(tendencia["periodos"], series, "Por 1.000", "Tendencia de nombres destacados")

        filas = []
        detalle = nomenclator.detalle_para_tabla(top_para_linea[:18])
        for item in detalle:
            filas.append(
                [
                    item["nombre"],
                    item["genero"],
                    item["frecuencia_acumulada"],
                    item["num_periodos"],
                    f"{item['pico_tanto_por_mil']:.2f}",
                    item["patron"],
                ]
            )
        self.table.set_rows(filas)

        self.top_text.delete("1.0", tk.END)
        top_10 = top_para_linea[:10]
        posicion = 1
        for nombre in top_10:
            self.top_text.insert(tk.END, f"{posicion:02d}. {nombre.texto} ({nombre.genero}) · {nombre.frecuencia_acumulada}\n")
            posicion += 1

        evolucion = nomenclator.evolucion_simples_compuestos(genero=genero)
        ultimo = None
        for item in reversed(evolucion):
            if item["frecuencia_simples"] > 0 or item["frecuencia_compuestos"] > 0:
                ultimo = item
                break
        if ultimo is None:
            self.simples_label.configure(text="No hay información disponible.")
        else:
            texto = (
                f"Periodo: {ultimo['periodo']}\n"
                f"Simples: {ultimo['num_simples']} nombres · {ultimo['frecuencia_simples']} registros\n"
                f"Compuestos: {ultimo['num_compuestos']} nombres · {ultimo['frecuencia_compuestos']} registros"
            )
            self.simples_label.configure(text=texto)

        recientes = self._filtrar_visibles(nomenclator.de_moda_al_final(2, genero=genero), nombres)[:3]
        resurgidos = self._filtrar_visibles(nomenclator.resurgen(2, 2, genero=genero), nombres)[:3]
        persistentes = self._filtrar_visibles(nomenclator.presentes_al_menos_n_periodos(7, genero=genero), nombres)[:3]
        texto_patrones = "Persistentes: "
        texto_patrones += self._unir_nombres(persistentes) if persistentes else "sin casos"
        texto_patrones += "\nRecientes: "
        texto_patrones += self._unir_nombres(recientes) if recientes else "sin casos"
        texto_patrones += "\nResurgidos: "
        texto_patrones += self._unir_nombres(resurgidos) if resurgidos else "sin casos"
        self.patrones_label.configure(text=texto_patrones)

        self.iniciales_text.delete("1.0", tk.END)
        for item in nomenclator.letra_mas_frecuente_por_periodo(genero=genero):
            self.iniciales_text.insert(tk.END, f"{item['periodo']}: {item['letra']} ({item['frecuencia']})\n")

    def _abrir_detalle(self, _evento) -> None:
        fila = self.table.get_selected_row()
        if fila is None:
            return
        self.controller.abrir_detalle_nombre(fila[0], fila[1])

    def _unir_nombres(self, nombres) -> str:
        textos: list[str] = []
        for nombre in nombres:
            textos.append(nombre.texto)
        return ", ".join(textos)

    def _filtrar_visibles(self, candidatos, visibles):
        visibles_set = set(visibles)
        resultados = []
        for candidato in candidatos:
            if candidato in visibles_set:
                resultados.append(candidato)
        return resultados

    def _obtener_top_visible(self, nombres):
        ordenados = self._ordenar_por_frecuencia_visible(nombres)
        if ordenados:
            return ordenados[0]
        return None

    def _ordenar_por_frecuencia_visible(self, nombres):
        ordenados = list(nombres)
        ordenados.sort(key=self._clave_frecuencia_visible, reverse=True)
        return ordenados

    def _clave_frecuencia_visible(self, nombre) -> int:
        return self._frecuencia_visible(nombre, self.controller.filtros["periodo"])

    def _frecuencia_visible(self, nombre, periodo_actual: str) -> int:
        if periodo_actual != "Todos":
            registro = nombre.registro_en(periodo_actual)
            if registro is None:
                return 0
            return registro.frecuencia
        return nombre.frecuencia_acumulada

    def _acumulado_inicial_visible(self, nombres, periodo_actual: str) -> dict[str, int]:
        acumulados: dict[str, int] = {}
        for nombre in nombres:
            if not nombre.texto:
                continue
            inicial = nombre.texto[0]
            frecuencia = self._frecuencia_visible(nombre, periodo_actual)
            if inicial not in acumulados:
                acumulados[inicial] = 0
            acumulados[inicial] += frecuencia
        pares = list(acumulados.items())
        pares.sort(key=self._orden_par, reverse=True)
        return dict(pares)

    def _longitud_media_visible(self, nombres, periodo_actual: str) -> float:
        suma_ponderada = 0
        total_frecuencia = 0
        for nombre in nombres:
            if periodo_actual != "Todos":
                registro = nombre.registro_en(periodo_actual)
                if registro is None:
                    continue
                suma_ponderada += nombre.longitud * registro.frecuencia
                total_frecuencia += registro.frecuencia
                continue

            for periodo in self.controller.nomenclator.periodos:
                registro = nombre.registro_en(periodo)
                if registro is None:
                    continue
                suma_ponderada += nombre.longitud * registro.frecuencia
                total_frecuencia += registro.frecuencia

        if total_frecuencia == 0:
            return 0.0
        return suma_ponderada / total_frecuencia

    def _orden_par(self, item: tuple[str, int]) -> int:
        return item[1]


class RankingsView(BaseView):
    TITLE = "Rankings"
    SUBTITLE = "Consultas rápidas de dominio histórico, persistencia y acumulados."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.current_names = []
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        controles = ctk.CTkFrame(
            self,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        controles.grid(row=0, column=0, columnspan=2, padx=6, pady=6, sticky="ew")

        self.modo_var = ctk.StringVar(value="Top N histórico")
        self.n_var = ctk.StringVar(value="10")

        ctk.CTkOptionMenu(
            controles,
            values=["Top N histórico", "Más frecuentes por género", "Presentes al menos N periodos"],
            variable=self.modo_var,
            fg_color=COLORES["tarjeta_elevada"],
            button_color=COLORES["tarjeta_elevada"],
            button_hover_color=COLORES["acento"],
            dropdown_fg_color=COLORES["tarjeta"],
        ).grid(row=0, column=0, padx=14, pady=14)

        ctk.CTkEntry(
            controles,
            textvariable=self.n_var,
            width=110,
            fg_color=COLORES["tarjeta_elevada"],
            border_color=COLORES["borde"],
        ).grid(row=0, column=1, padx=8, pady=14)

        ctk.CTkButton(
            controles,
            text="Calcular",
            command=self.refresh,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=2, padx=8, pady=14)

        ctk.CTkButton(
            controles,
            text="Limpiar",
            command=self._limpiar,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["borde"],
        ).grid(row=0, column=3, padx=8, pady=14)

        ctk.CTkButton(
            controles,
            text="Exportar resultado",
            command=self._exportar_resultado,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento"],
        ).grid(row=0, column=4, padx=(8, 14), pady=14)

        self.table = DataTableFrame(
            self,
            ["Nombre", "Género", "Frecuencia acumulada", "Periodos", "Pico por 1.000", "Patrón"],
            on_double_click=self._detalle,
        )
        self.table.grid(row=1, column=0, padx=6, pady=6, sticky="nsew")

        self.chart = ChartFrame(self, "Ranking visual")
        self.chart.grid(row=1, column=1, padx=6, pady=6, sticky="nsew")

    def refresh(self) -> None:
        try:
            n = int(self.n_var.get().strip() or "0")
            if n <= 0:
                raise ValueError
        except ValueError:
            self.controller.mostrar_estado("El valor de N debe ser un entero positivo.", COLORES["error"])
            self.chart.show_empty("N inválido.", "Ranking visual")
            self.table.set_rows([])
            return

        genero = self.controller.filtros["genero"]
        nomenclator = self.controller.nomenclator
        modo = self.modo_var.get()
        self.controller.mostrar_estado("Calculando ranking...", COLORES["acento_secundario"])

        if modo == "Top N histórico":
            self.current_names = nomenclator.top_n_nombres(n, genero=genero)
        elif modo == "Más frecuentes por género":
            self.current_names = nomenclator.top_n_nombres(n, genero=genero)
        else:
            self.current_names = nomenclator.presentes_al_menos_n_periodos(n, genero=genero)

        filas = []
        etiquetas = []
        valores = []
        for nombre in self.current_names:
            filas.append(
                [
                    nombre.texto,
                    nombre.genero,
                    nombre.frecuencia_acumulada,
                    nombre.num_periodos,
                    f"{nombre.pico_tanto_por_mil:.2f}",
                    nomenclator.etiqueta_patron(nombre),
                ]
            )
            etiquetas.append(nombre.texto)
            valores.append(nombre.frecuencia_acumulada)

        self.table.set_rows(filas)
        self.chart.plot_barh(etiquetas, valores, "Ranking visual", COLORES["acento"])
        self.controller.mostrar_estado(f"Ranking actualizado con {len(self.current_names)} filas.", COLORES["exito"])

    def _limpiar(self) -> None:
        self.n_var.set("10")
        self.modo_var.set("Top N histórico")
        self.refresh()

    def _exportar_resultado(self) -> None:
        self.controller.exportar_lista_nombres(self.current_names or self.controller.obtener_nombres_filtrados())

    def _detalle(self, _evento) -> None:
        fila = self.table.get_selected_row()
        if fila is not None:
            self.controller.abrir_detalle_nombre(fila[0], fila[1])


class TendenciasView(BaseView):
    TITLE = "Tendencias"
    SUBTITLE = "Comparativa temporal para varios nombres con lectura detallada por serie."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.selector = MultiNameSelector(self, controller, "Selección múltiple")
        self.selector.grid(row=0, column=0, padx=6, pady=6, sticky="ns")

        contenido = ctk.CTkFrame(self, fg_color="transparent")
        contenido.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        contenido.grid_columnconfigure(0, weight=1)
        contenido.grid_rowconfigure(1, weight=1)

        controles = ctk.CTkFrame(
            contenido,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        controles.grid(row=0, column=0, sticky="ew")
        self.metrica_var = ctk.StringVar(value="tanto_por_mil")
        ctk.CTkOptionMenu(
            controles,
            values=["tanto_por_mil", "frecuencia"],
            variable=self.metrica_var,
            fg_color=COLORES["tarjeta_elevada"],
            button_color=COLORES["tarjeta_elevada"],
            button_hover_color=COLORES["acento"],
            dropdown_fg_color=COLORES["tarjeta"],
        ).grid(row=0, column=0, padx=14, pady=14)
        ctk.CTkButton(
            controles,
            text="Actualizar gráfico",
            command=self.refresh,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=1, padx=8, pady=14)

        self.chart = ChartFrame(contenido, "Tendencia comparada")
        self.chart.grid(row=1, column=0, pady=6, sticky="nsew")

        self.summary = ctk.CTkScrollableFrame(
            contenido,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
            height=220,
        )
        self.summary.grid(row=2, column=0, pady=6, sticky="nsew")
        self.summary.grid_columnconfigure(0, weight=1)

    def refresh(self) -> None:
        self.selector.refresh_options()
        seleccion = self.selector.get_selected()
        if not seleccion:
            sugeridos = self.controller.nomenclator.top_n_nombres(3, genero=self.controller.filtros["genero"])
            seleccion = []
            for nombre in sugeridos:
                seleccion.append((nombre.texto, nombre.genero))
            self.selector.set_selection(seleccion)

        metrica = self.metrica_var.get()
        tendencia = self.controller.nomenclator.graficar_tendencia(seleccion, metrica)

        series = []
        for serie in tendencia["series"]:
            series.append({"etiqueta": f"{serie['nombre']} ({serie['genero']})", "valores": serie["valores"]})
        ylabel = "Por 1.000" if metrica == "tanto_por_mil" else "Frecuencia"
        self.chart.plot_line(tendencia["periodos"], series, ylabel, "Tendencia comparada")

        for widget in self.summary.winfo_children():
            widget.destroy()

        fila = 0
        for texto, genero in seleccion:
            nombre = self.controller.nomenclator.obtener_nombre(texto, genero)
            if nombre is None:
                continue
            resumen = self.controller.nomenclator.resumen_nombre(nombre)
            tarjeta = ctk.CTkFrame(
                self.summary,
                fg_color=COLORES["tarjeta_elevada"],
                corner_radius=16,
                border_color=COLORES["borde"],
                border_width=1,
            )
            tarjeta.grid(row=fila, column=0, padx=10, pady=8, sticky="ew")
            tarjeta.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(
                tarjeta,
                text=f"{resumen['nombre']} · {resumen['genero']}",
                font=("Segoe UI Semibold", 14),
                text_color=COLORES["texto"],
            ).grid(row=0, column=0, padx=14, pady=(12, 6), sticky="w")
            ctk.CTkLabel(
                tarjeta,
                text=(
                    f"Pico máximo: {resumen['pico_tanto_por_mil']:.2f} por 1.000\n"
                    f"Periodos activos: {resumen['periodos_activos']}\n"
                    f"Variación máxima: {resumen['variacion_maxima']:.2f}\n"
                    f"Último periodo disponible: {resumen['ultimo_periodo']}"
                ),
                justify="left",
                font=FUENTES["texto_pequeno"],
                text_color=COLORES["texto_secundario"],
            ).grid(row=1, column=0, padx=14, pady=(0, 12), sticky="w")
            fila += 1


class ComparativasView(BaseView):
    TITLE = "Comparativas"
    SUBTITLE = "Comparación transversal de nombres en la métrica que más convenga."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.selector = MultiNameSelector(self, controller, "Nombres a comparar")
        self.selector.grid(row=0, column=0, padx=6, pady=6, sticky="ns")

        panel = ctk.CTkFrame(self, fg_color="transparent")
        panel.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_rowconfigure(2, weight=1)

        controles = ctk.CTkFrame(
            panel,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        controles.grid(row=0, column=0, sticky="ew")
        self.tipo_var = ctk.StringVar(value="tanto por mil")
        ctk.CTkOptionMenu(
            controles,
            values=["tanto por mil", "frecuencia absoluta", "periodos activos", "crecimiento entre periodos"],
            variable=self.tipo_var,
            fg_color=COLORES["tarjeta_elevada"],
            button_color=COLORES["tarjeta_elevada"],
            button_hover_color=COLORES["acento"],
            dropdown_fg_color=COLORES["tarjeta"],
            width=220,
        ).grid(row=0, column=0, padx=14, pady=14)
        ctk.CTkButton(
            controles,
            text="Comparar",
            command=self.refresh,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=1, padx=8, pady=14)
        ctk.CTkButton(
            controles,
            text="Abrir detalle",
            command=self._abrir_detalle,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento"],
        ).grid(row=0, column=2, padx=8, pady=14)

        self.chart = ChartFrame(panel, "Comparativa")
        self.chart.grid(row=1, column=0, pady=6, sticky="nsew")

        self.table = DataTableFrame(
            panel,
            ["Nombre", "Género", "Métrica principal", "Frecuencia acumulada", "Periodos activos", "Último periodo"],
            on_double_click=self._doble_click,
        )
        self.table.grid(row=2, column=0, pady=6, sticky="nsew")

    def refresh(self) -> None:
        self.selector.refresh_options()
        seleccion = self.selector.get_selected()
        if not seleccion:
            self.chart.show_empty("Selecciona al menos un nombre para comparar.", "Comparativa")
            self.table.set_rows([])
            return

        tipo = self.tipo_var.get()
        etiquetas = []
        valores = []
        filas = []
        nomenclator = self.controller.nomenclator
        periodo_actual = self.controller.filtros["periodo"]

        for texto, genero in seleccion:
            nombre = nomenclator.obtener_nombre(texto, genero)
            if nombre is None:
                continue

            metrica = self._resolver_metrica(nombre, tipo, periodo_actual)
            etiquetas.append(nombre.texto)
            valores.append(metrica)
            filas.append(
                [
                    nombre.texto,
                    nombre.genero,
                    f"{metrica:.2f}",
                    nombre.frecuencia_acumulada,
                    nombre.num_periodos,
                    nombre.ultimo_periodo(nomenclator.periodos),
                ]
            )

        self.table.set_rows(filas)
        self.chart.plot_barh(etiquetas, valores, f"Comparativa · {tipo}", COLORES["acento_secundario"])

    def _resolver_metrica(self, nombre, tipo: str, periodo_actual: str) -> float:
        if tipo == "periodos activos":
            return float(nombre.num_periodos)
        if tipo == "frecuencia absoluta":
            if periodo_actual != "Todos":
                registro = nombre.registro_en(periodo_actual)
                return float(registro.frecuencia) if registro else 0.0
            return float(nombre.frecuencia_acumulada)
        if tipo == "crecimiento entre periodos":
            return float(self.controller.obtener_mayor_incremento(nombre))
        if periodo_actual != "Todos":
            registro = nombre.registro_en(periodo_actual)
            return float(registro.tanto_por_mil) if registro else 0.0
        return float(nombre.pico_tanto_por_mil)

    def _abrir_detalle(self) -> None:
        fila = self.table.get_selected_row()
        if fila is not None:
            self.controller.abrir_detalle_nombre(fila[0], fila[1])

    def _doble_click(self, _evento) -> None:
        self._abrir_detalle()


class PatronesView(BaseView):
    TITLE = "Patrones"
    SUBTITLE = "Detección guiada de persistencias, olvidos, modas recientes y resurgimientos."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        controles = ctk.CTkFrame(
            self,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        controles.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
        self.n_var = ctk.StringVar(value="3")
        self.m_var = ctk.StringVar(value="2")
        ctk.CTkLabel(controles, text="n", text_color=COLORES["texto"]).grid(row=0, column=0, padx=(14, 8), pady=14)
        ctk.CTkEntry(controles, textvariable=self.n_var, width=90, fg_color=COLORES["tarjeta_elevada"], border_color=COLORES["borde"]).grid(row=0, column=1, pady=14)
        ctk.CTkLabel(controles, text="m", text_color=COLORES["texto"]).grid(row=0, column=2, padx=(14, 8), pady=14)
        ctk.CTkEntry(controles, textvariable=self.m_var, width=90, fg_color=COLORES["tarjeta_elevada"], border_color=COLORES["borde"]).grid(row=0, column=3, pady=14)
        ctk.CTkButton(
            controles,
            text="Ejecutar análisis",
            command=self.refresh,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=4, padx=14, pady=14)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll.grid(row=1, column=0, padx=6, pady=6, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)

    def refresh(self) -> None:
        try:
            n = int(self.n_var.get().strip() or "0")
            m = int(self.m_var.get().strip() or "0")
            if n <= 0 or m < 0:
                raise ValueError
        except ValueError:
            self.controller.mostrar_estado("Los parámetros n y m deben ser enteros válidos.", COLORES["error"])
            return

        for widget in self.scroll.winfo_children():
            widget.destroy()

        genero = self.controller.filtros["genero"]
        nomenclator = self.controller.nomenclator
        bloques = [
            ("Persistente", COLORES["exito"], nomenclator.presentes_al_menos_n_periodos(n, genero=genero), f"Nombres presentes al menos en {n} periodos."),
            ("Olvidado", COLORES["aviso"], nomenclator.de_moda_al_principio(n, genero=genero), f"Nombres fuertes al inicio y ausentes después de los primeros {n} periodos."),
            ("Reciente", COLORES["acento_secundario"], nomenclator.de_moda_al_final(n, genero=genero), f"Nombres presentes en los últimos {n} periodos y no vistos antes."),
            ("Resurgido", COLORES["error"], nomenclator.resurgen(n, m, genero=genero), f"Nombres con moda durante {n} periodos, ausencia de {m} periodos y vuelta posterior."),
        ]

        fila = 0
        for titulo, color, nombres, descripcion in bloques:
            tarjeta = ctk.CTkFrame(
                self.scroll,
                fg_color=COLORES["tarjeta"],
                corner_radius=18,
                border_color=COLORES["borde"],
                border_width=1,
            )
            tarjeta.grid(row=fila, column=0, padx=6, pady=8, sticky="ew")
            tarjeta.grid_columnconfigure(0, weight=1)

            cabecera = ctk.CTkFrame(tarjeta, fg_color="transparent")
            cabecera.grid(row=0, column=0, padx=16, pady=(14, 8), sticky="ew")
            cabecera.grid_columnconfigure(1, weight=1)
            chip = crear_chip(cabecera, titulo, color)
            chip.grid(row=0, column=0, padx=(0, 10), sticky="w")
            ctk.CTkLabel(
                cabecera,
                text=descripcion,
                font=FUENTES["texto_pequeno"],
                text_color=COLORES["texto_secundario"],
                justify="left",
                wraplength=860,
            ).grid(row=0, column=1, sticky="w")

            texto = ctk.CTkTextbox(tarjeta, height=120, fg_color=COLORES["tarjeta_elevada"], border_width=0)
            texto.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="ew")
            if not nombres:
                texto.insert("1.0", "No se han encontrado casos con los parámetros indicados.")
            else:
                posicion = 1
                for nombre in nombres[:18]:
                    texto.insert("end", f"{posicion:02d}. {nombre.texto} · {nombre.genero} · {nombre.num_periodos} periodos\n")
                    posicion += 1
            texto.configure(state="disabled")
            fila += 1

        self.controller.mostrar_estado("Patrones recalculados correctamente.", COLORES["exito"])


class DiversificacionView(BaseView):
    TITLE = "Diversificación"
    SUBTITLE = "Seguimiento de la concentración del top N de nombres por periodo."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        controles = ctk.CTkFrame(
            self,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        controles.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
        self.n_var = ctk.StringVar(value="10")
        ctk.CTkLabel(controles, text="Top N", text_color=COLORES["texto"]).grid(row=0, column=0, padx=(14, 8), pady=14)
        ctk.CTkEntry(controles, textvariable=self.n_var, width=100, fg_color=COLORES["tarjeta_elevada"], border_color=COLORES["borde"]).grid(row=0, column=1, pady=14)
        ctk.CTkButton(
            controles,
            text="Calcular",
            command=self.refresh,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=2, padx=14, pady=14)

        panel = ctk.CTkFrame(self, fg_color="transparent")
        panel.grid(row=1, column=0, padx=6, pady=6, sticky="nsew")
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_columnconfigure(1, weight=1)
        panel.grid_rowconfigure(0, weight=1)

        self.chart = ChartFrame(panel, "Concentración del top N")
        self.chart.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")
        self.table = DataTableFrame(panel, ["Periodo", "Concentración por 1.000", "Nombres top"], on_double_click=None)
        self.table.grid(row=0, column=1, padx=6, pady=6, sticky="nsew")

    def refresh(self) -> None:
        try:
            n = int(self.n_var.get().strip() or "0")
            if n <= 0:
                raise ValueError
        except ValueError:
            self.chart.show_empty("El valor de N debe ser positivo.", "Concentración del top N")
            self.table.set_rows([])
            self.controller.mostrar_estado("El valor de N no es válido.", COLORES["error"])
            return

        genero = self.controller.filtros["genero"]
        datos = self.controller.nomenclator.concentracion_top_n(n, genero=genero)
        filas = []
        valores = []
        periodos = []
        for item in datos:
            filas.append([item["periodo"], f"{item['concentracion']:.2f}", ", ".join(item["nombres"])])
            valores.append(item["concentracion"])
            periodos.append(item["periodo"])
        self.table.set_rows(filas)
        self.chart.plot_area(periodos, valores, f"Concentración del top {n}")
        self.controller.mostrar_estado("Concentración calculada.", COLORES["exito"])


class DatosView(BaseView):
    TITLE = "Datos"
    SUBTITLE = "Exploración completa del dataset cargado con ordenación y detalle por periodo."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        resumen = ctk.CTkFrame(
            self,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        resumen.grid(row=0, column=0, padx=6, pady=6, sticky="ew")
        self.info_label = ctk.CTkLabel(resumen, text="", text_color=COLORES["texto_secundario"], font=FUENTES["texto"])
        self.info_label.grid(row=0, column=0, padx=14, pady=14, sticky="w")

        self.table = DataTableFrame(
            self,
            ["Nombre", "Género", "Periodo", "Frecuencia", "Por 1.000", "Compuesto", "Longitud"],
            on_double_click=self._detalle,
        )
        self.table.grid(row=1, column=0, padx=6, pady=6, sticky="nsew")

    def refresh(self) -> None:
        filas = []
        periodo_actual = self.controller.filtros["periodo"]
        for nombre in self.controller.obtener_nombres_filtrados():
            for periodo in self.controller.nomenclator.periodos:
                if periodo_actual != "Todos" and periodo != periodo_actual:
                    continue
                registro = nombre.registro_en(periodo)
                if registro is None:
                    continue
                filas.append(
                    [
                        nombre.texto,
                        nombre.genero,
                        periodo,
                        registro.frecuencia,
                        registro.tanto_por_mil,
                        nombre.es_compuesto,
                        nombre.longitud,
                    ]
                )
        filas_render = []
        for fila in filas:
            filas_render.append(
                [
                    fila[0],
                    fila[1],
                    fila[2],
                    fila[3],
                    f"{fila[4]:.2f}",
                    "Sí" if fila[5] else "No",
                    fila[6],
                ]
            )

        self.table.set_rows(filas_render)
        self.info_label.configure(text=f"{len(filas_render)} registros visibles en la tabla detallada.")

    def _detalle(self, _evento) -> None:
        fila = self.table.get_selected_row()
        if fila is not None:
            self.controller.abrir_detalle_nombre(fila[0], fila[1])


class ExportView(BaseView):
    TITLE = "Exportación"
    SUBTITLE = "Salida controlada a Excel desde el dataset completo o la selección visible."

    def __init__(self, master, controller) -> None:
        super().__init__(master, controller)
        self.grid_columnconfigure(0, weight=1)

        tarjeta = ctk.CTkFrame(
            self,
            fg_color=COLORES["tarjeta"],
            corner_radius=18,
            border_color=COLORES["borde"],
            border_width=1,
        )
        tarjeta.grid(row=0, column=0, padx=12, pady=12, sticky="n")
        tarjeta.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            tarjeta,
            text="Centro de exportación",
            font=FUENTES["titulo_vista"],
            text_color=COLORES["texto"],
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        ctk.CTkLabel(
            tarjeta,
            text=(
                "Puedes exportar el dataset completo, la selección filtrada o abrir "
                "el modal de exportación para elegir ruta y nombre de archivo."
            ),
            font=FUENTES["texto"],
            text_color=COLORES["texto_secundario"],
            wraplength=780,
            justify="left",
        ).grid(row=1, column=0, padx=20, pady=(0, 18), sticky="w")

        botones = [
            ("Exportar dataset completo", partial(self.controller.exportar_rapido, "Dataset completo")),
            ("Exportar selección filtrada", partial(self.controller.exportar_rapido, "Selección filtrada")),
            ("Abrir modal de exportación", self.controller.abrir_exportacion),
        ]

        fila = 2
        for texto, comando in botones:
            ctk.CTkButton(
                tarjeta,
                text=texto,
                command=comando,
                fg_color=COLORES["tarjeta_elevada"],
                hover_color=COLORES["acento"],
                height=44,
            ).grid(row=fila, column=0, padx=20, pady=8, sticky="ew")
            fila += 1

        info = SectionCard(tarjeta, "Qué se incluye", "Cada exportación genera hojas de resumen, detalle y concentración.")
        info.grid(row=fila, column=0, padx=20, pady=(12, 20), sticky="ew")
        ctk.CTkLabel(
            info,
            text=(
                "Resumen: una fila por nombre.\n"
                "Detalle: una fila por nombre y periodo.\n"
                "Concentración: suma del top 10 por periodo."
            ),
            justify="left",
            text_color=COLORES["texto"],
            font=FUENTES["texto"],
        ).grid(row=2, column=0, padx=14, pady=(0, 14), sticky="w")

    def refresh(self) -> None:
        self.controller.mostrar_estado("La exportación está lista para configurarse.", COLORES["texto_secundario"])
