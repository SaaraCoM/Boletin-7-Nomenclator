from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import customtkinter as ctk


COLORES = {
    "fondo": "#081826",
    "fondo_secundario": "#0E2A3B",
    "tarjeta": "#13293D",
    "tarjeta_elevada": "#183B52",
    "acento": "#5BC0BE",
    "acento_secundario": "#8FD8FF",
    "texto": "#EEF7F8",
    "texto_secundario": "#B8D7DC",
    "borde": "#2A4A5E",
    "exito": "#7ED6A5",
    "aviso": "#F2C97D",
    "error": "#F28C8C",
}

FUENTES = {
    "titulo_app": ("Segoe UI Semibold", 26),
    "titulo_vista": ("Segoe UI Semibold", 24),
    "subtitulo": ("Segoe UI", 13),
    "kpi_numero": ("Segoe UI Semibold", 28),
    "kpi_titulo": ("Segoe UI", 13),
    "texto": ("Segoe UI", 12),
    "texto_pequeno": ("Segoe UI", 11),
    "boton": ("Segoe UI Semibold", 12),
}


def configurar_tema() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")


def crear_frame_tarjeta(master, padding: int = 16, elevada: bool = False) -> ctk.CTkFrame:
    color = COLORES["tarjeta_elevada"] if elevada else COLORES["tarjeta"]
    return ctk.CTkFrame(
        master,
        corner_radius=18,
        fg_color=color,
        border_color=COLORES["borde"],
        border_width=1,
    )


def estilizar_treeview(root: tk.Misc) -> ttk.Style:
    estilo = ttk.Style(root)
    estilo.theme_use("default")
    estilo.configure(
        "Dashboard.Treeview",
        background=COLORES["tarjeta"],
        fieldbackground=COLORES["tarjeta"],
        foreground=COLORES["texto"],
        borderwidth=0,
        rowheight=30,
        font=FUENTES["texto"],
    )
    estilo.map(
        "Dashboard.Treeview",
        background=[("selected", COLORES["acento"])],
        foreground=[("selected", COLORES["fondo"])],
    )
    estilo.configure(
        "Dashboard.Treeview.Heading",
        background=COLORES["tarjeta_elevada"],
        foreground=COLORES["texto"],
        borderwidth=0,
        padding=8,
        font=("Segoe UI Semibold", 11),
    )
    estilo.map(
        "Dashboard.Treeview.Heading",
        background=[("active", COLORES["acento_secundario"])],
        foreground=[("active", COLORES["fondo"])],
    )
    return estilo
