from __future__ import annotations

from functools import partial
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk

from .componentes import ChartFrame
from .estilos import COLORES, FUENTES


class BaseDialog(ctk.CTkToplevel):
    def __init__(self, master, titulo: str, ancho: int = 640, alto: int = 420) -> None:
        super().__init__(master)
        self.title(titulo)
        self.geometry(f"{ancho}x{alto}")
        self.configure(fg_color=COLORES["fondo_secundario"])
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.container = ctk.CTkFrame(
            self,
            fg_color=COLORES["tarjeta"],
            corner_radius=20,
            border_color=COLORES["borde"],
            border_width=1,
        )
        self.container.grid(row=0, column=0, padx=18, pady=18, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)

    def close(self) -> None:
        self.grab_release()
        self.destroy()


class ToastPopup(ctk.CTkToplevel):
    def __init__(self, master, mensaje: str, color: str) -> None:
        super().__init__(master)
        self.overrideredirect(True)
        self.configure(fg_color=color)
        self.attributes("-topmost", True)
        ancho = 320
        alto = 60
        x = master.winfo_rootx() + master.winfo_width() - ancho - 30
        y = master.winfo_rooty() + 35
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
        label = ctk.CTkLabel(
            self,
            text=mensaje,
            text_color=COLORES["fondo"],
            font=("Segoe UI Semibold", 12),
        )
        label.pack(expand=True, fill="both", padx=16, pady=14)
        self.after(2200, self.destroy)


class ConfirmDialog(BaseDialog):
    def __init__(self, master, titulo: str, mensaje: str, on_confirm) -> None:
        super().__init__(master, titulo, ancho=430, alto=220)
        self.on_confirm = on_confirm

        label = ctk.CTkLabel(
            self.container,
            text=mensaje,
            justify="left",
            wraplength=360,
            font=FUENTES["texto"],
            text_color=COLORES["texto"],
        )
        label.grid(row=0, column=0, padx=20, pady=(28, 24), sticky="ew")

        botones = ctk.CTkFrame(self.container, fg_color="transparent")
        botones.grid(row=1, column=0, padx=20, pady=(0, 18), sticky="e")

        cancelar = ctk.CTkButton(
            botones,
            text="Cancelar",
            command=self.close,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["borde"],
        )
        cancelar.grid(row=0, column=0, padx=6)

        aceptar = ctk.CTkButton(
            botones,
            text="Confirmar",
            command=self._confirmar,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        )
        aceptar.grid(row=0, column=1, padx=6)

    def _confirmar(self) -> None:
        self.on_confirm()
        self.close()


class FiltersDialog(BaseDialog):
    def __init__(self, master, filtros_actuales: dict, on_apply) -> None:
        super().__init__(master, "Filtros avanzados", ancho=460, alto=300)
        self.on_apply = on_apply

        titulo = ctk.CTkLabel(
            self.container,
            text="Filtros avanzados",
            font=FUENTES["titulo_vista"],
            text_color=COLORES["texto"],
        )
        titulo.grid(row=0, column=0, padx=20, pady=(20, 8), sticky="w")

        subtitulo = ctk.CTkLabel(
            self.container,
            text="Aplica restricciones adicionales sobre el conjunto visible en todas las vistas.",
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["texto_secundario"],
            wraplength=380,
            justify="left",
        )
        subtitulo.grid(row=1, column=0, padx=20, pady=(0, 18), sticky="w")

        self.minimo_periodos = ctk.StringVar(value=str(filtros_actuales.get("minimo_periodos", 0)))
        self.solo_compuestos = ctk.BooleanVar(value=filtros_actuales.get("solo_compuestos", False))

        ctk.CTkLabel(
            self.container,
            text="Presente al menos en N periodos",
            font=FUENTES["texto"],
            text_color=COLORES["texto"],
        ).grid(row=2, column=0, padx=20, sticky="w")

        entrada = ctk.CTkEntry(
            self.container,
            textvariable=self.minimo_periodos,
            fg_color=COLORES["tarjeta_elevada"],
            border_color=COLORES["borde"],
            width=120,
        )
        entrada.grid(row=3, column=0, padx=20, pady=(8, 16), sticky="w")

        check = ctk.CTkCheckBox(
            self.container,
            text="Mostrar solo nombres compuestos",
            variable=self.solo_compuestos,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["texto"],
        )
        check.grid(row=4, column=0, padx=20, pady=6, sticky="w")

        botones = ctk.CTkFrame(self.container, fg_color="transparent")
        botones.grid(row=5, column=0, padx=20, pady=24, sticky="e")

        ctk.CTkButton(
            botones,
            text="Cerrar",
            command=self.close,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["borde"],
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            botones,
            text="Aplicar",
            command=self._aplicar,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=1, padx=6)

    def _aplicar(self) -> None:
        try:
            minimo = int(self.minimo_periodos.get().strip() or "0")
            if minimo < 0:
                raise ValueError
        except ValueError:
            self.master.mostrar_toast("El número mínimo de periodos no es válido.", "error")
            return

        self.on_apply(
            {
                "minimo_periodos": minimo,
                "solo_compuestos": self.solo_compuestos.get(),
            }
        )
        self.close()


class ExportDialog(BaseDialog):
    def __init__(self, master, on_export) -> None:
        super().__init__(master, "Exportación", ancho=560, alto=360)
        self.on_export = on_export
        self.ruta_var = ctk.StringVar(value=str(Path.cwd()))
        self.nombre_var = ctk.StringVar(value="nomenclator_analytics.xlsx")
        self.tipo_var = ctk.StringVar(value="Dataset completo")
        self._crear_ui()

    def _crear_ui(self) -> None:
        ctk.CTkLabel(
            self.container,
            text="Exportación Excel",
            font=FUENTES["titulo_vista"],
            text_color=COLORES["texto"],
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        ctk.CTkLabel(
            self.container,
            text="Tipo de exportación",
            font=FUENTES["texto"],
            text_color=COLORES["texto"],
        ).grid(row=1, column=0, padx=20, sticky="w")

        ctk.CTkOptionMenu(
            self.container,
            values=["Dataset completo", "Selección filtrada", "Top 20 histórico"],
            variable=self.tipo_var,
            fg_color=COLORES["tarjeta_elevada"],
            button_color=COLORES["tarjeta_elevada"],
            button_hover_color=COLORES["acento"],
            dropdown_fg_color=COLORES["tarjeta"],
        ).grid(row=2, column=0, padx=20, pady=(8, 16), sticky="ew")

        ctk.CTkLabel(
            self.container,
            text="Ruta de destino",
            font=FUENTES["texto"],
            text_color=COLORES["texto"],
        ).grid(row=3, column=0, padx=20, sticky="w")

        frame_ruta = ctk.CTkFrame(self.container, fg_color="transparent")
        frame_ruta.grid(row=4, column=0, padx=20, pady=(8, 16), sticky="ew")
        frame_ruta.grid_columnconfigure(0, weight=1)

        ctk.CTkEntry(
            frame_ruta,
            textvariable=self.ruta_var,
            fg_color=COLORES["tarjeta_elevada"],
            border_color=COLORES["borde"],
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkButton(
            frame_ruta,
            text="Examinar",
            command=self._seleccionar_ruta,
            width=110,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento"],
        ).grid(row=0, column=1, padx=(8, 0))

        ctk.CTkLabel(
            self.container,
            text="Nombre del archivo",
            font=FUENTES["texto"],
            text_color=COLORES["texto"],
        ).grid(row=5, column=0, padx=20, sticky="w")

        ctk.CTkEntry(
            self.container,
            textvariable=self.nombre_var,
            fg_color=COLORES["tarjeta_elevada"],
            border_color=COLORES["borde"],
        ).grid(row=6, column=0, padx=20, pady=(8, 10), sticky="ew")

        ctk.CTkLabel(
            self.container,
            text="Formato: Excel (.xlsx)",
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["texto_secundario"],
        ).grid(row=7, column=0, padx=20, sticky="w")

        botones = ctk.CTkFrame(self.container, fg_color="transparent")
        botones.grid(row=8, column=0, padx=20, pady=24, sticky="e")

        ctk.CTkButton(
            botones,
            text="Cancelar",
            command=self.close,
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["borde"],
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            botones,
            text="Confirmar exportación",
            command=self._confirmar,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=1, padx=6)

    def _seleccionar_ruta(self) -> None:
        carpeta = filedialog.askdirectory(parent=self, initialdir=self.ruta_var.get())
        if carpeta:
            self.ruta_var.set(carpeta)

    def _confirmar(self) -> None:
        carpeta = Path(self.ruta_var.get().strip())
        nombre = self.nombre_var.get().strip()

        if not carpeta.exists():
            self.master.mostrar_toast("La carpeta de exportación no existe.", "error")
            return
        if not nombre:
            self.master.mostrar_toast("Debes indicar un nombre de archivo.", "error")
            return
        if not nombre.lower().endswith(".xlsx"):
            nombre = f"{nombre}.xlsx"

        self.on_export(
            {
                "tipo": self.tipo_var.get(),
                "ruta": str(carpeta / nombre),
            }
        )
        self.close()


class NombreDetailDialog(BaseDialog):
    def __init__(self, master, resumen: dict, tendencia: dict, on_compare, on_export) -> None:
        super().__init__(master, f"Detalle · {resumen['nombre']}", ancho=760, alto=580)
        self.resumen = resumen
        self.on_compare = on_compare
        self.on_export = on_export
        self._crear_ui(tendencia)

    def _crear_ui(self, tendencia: dict) -> None:
        cabecera = ctk.CTkFrame(self.container, fg_color="transparent")
        cabecera.grid(row=0, column=0, padx=20, pady=(20, 8), sticky="ew")
        cabecera.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            cabecera,
            text=f"{self.resumen['nombre']} · {self.resumen['genero']}",
            font=FUENTES["titulo_vista"],
            text_color=COLORES["texto"],
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            cabecera,
            text=f"Patrón detectado: {self.resumen['patron']}",
            font=FUENTES["texto_pequeno"],
            text_color=COLORES["acento_secundario"],
        ).grid(row=1, column=0, pady=(6, 0), sticky="w")

        grid_info = ctk.CTkFrame(self.container, fg_color="transparent")
        grid_info.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        for columna in range(2):
            grid_info.grid_columnconfigure(columna, weight=1)

        bloques = [
            ("Frecuencia acumulada", str(self.resumen["frecuencia_acumulada"])),
            ("Periodos activos", str(self.resumen["periodos_activos"])),
            ("Pico por 1.000", f"{self.resumen['pico_tanto_por_mil']:.2f}"),
            ("Último periodo", self.resumen["ultimo_periodo"]),
        ]

        indice = 0
        for titulo, valor in bloques:
            fila = indice // 2
            columna = indice % 2
            tarjeta = ctk.CTkFrame(
                grid_info,
                fg_color=COLORES["tarjeta_elevada"],
                corner_radius=16,
                border_color=COLORES["borde"],
                border_width=1,
            )
            tarjeta.grid(row=fila, column=columna, padx=6, pady=6, sticky="nsew")
            ctk.CTkLabel(
                tarjeta,
                text=titulo,
                font=FUENTES["texto_pequeno"],
                text_color=COLORES["texto_secundario"],
            ).pack(anchor="w", padx=14, pady=(12, 4))
            ctk.CTkLabel(
                tarjeta,
                text=valor,
                font=("Segoe UI Semibold", 18),
                text_color=COLORES["texto"],
            ).pack(anchor="w", padx=14, pady=(0, 12))
            indice += 1

        grafico = ChartFrame(self.container, "Tendencia individual")
        grafico.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")
        self.container.grid_rowconfigure(2, weight=1)

        series = []
        for serie in tendencia["series"]:
            etiqueta = f"{serie['nombre']} ({serie['genero']})"
            series.append({"etiqueta": etiqueta, "valores": serie["valores"]})
        grafico.plot_line(tendencia["periodos"], series, "Por 1.000", "Tendencia individual")

        botones = ctk.CTkFrame(self.container, fg_color="transparent")
        botones.grid(row=3, column=0, padx=20, pady=16, sticky="e")

        ctk.CTkButton(
            botones,
            text="Comparar",
            command=partial(self.on_compare, self.resumen["nombre"], self.resumen["genero"]),
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento"],
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            botones,
            text="Exportar",
            command=partial(self.on_export, self.resumen["nombre"], self.resumen["genero"]),
            fg_color=COLORES["tarjeta_elevada"],
            hover_color=COLORES["acento_secundario"],
        ).grid(row=0, column=1, padx=6)

        ctk.CTkButton(
            botones,
            text="Cerrar",
            command=self.close,
            fg_color=COLORES["acento"],
            hover_color=COLORES["acento_secundario"],
            text_color=COLORES["fondo"],
        ).grid(row=0, column=2, padx=6)
