"""Componentes de la interfaz del analizador de espacio en disco."""

from __future__ import annotations

import os
import time

from nicegui import run, ui

from core.models import NodoArchivo
from core.scanner import escanear_directorio
from ui.theme import PALETA, aplicar_estilos

COLUMNAS_TABLA: list[dict] = [
    {"name": "nombre", "label": "Nombre", "field": "nombre", "align": "left", "sortable": True},
    {"name": "extension", "label": "Ext.", "field": "extension", "align": "left", "sortable": True},
    {"name": "peso", "label": "Tamaño", "field": "peso", "align": "right", "sortable": True},
    {"name": "porcentaje", "label": "% del total", "field": "porcentaje", "align": "right"},
]

def _aplicar_opciones(grafico: ui.echart, opciones: dict) -> None:
    """Reemplaza las opciones de un ``ui.echart`` y lo actualiza.

    En NiceGUI 4 la propiedad ``options`` no tiene setter: se muta el
    diccionario en sitio y se reenvía al cliente.
    """
    grafico.options.clear()
    grafico.options.update(opciones)
    grafico.update()


def _tarjeta_kpi(titulo: str, icono: str, acento: str) -> tuple[ui.label, ui.label]:
    """Crea una tarjeta KPI con acento de color y devuelve (valor, pie)."""
    with ui.card().classes(f"kpi kpi-{acento} flex-1 p-4 gap-2"):
        with ui.row().classes("items-center gap-3 no-wrap"):
            with ui.element("div").classes("kpi-icono"):
                ui.icon(icono, size="1.5rem")
            with ui.column().classes("gap-0"):
                ui.label(titulo).classes("text-xs uppercase tracking-wide opacity-60")
                valor = ui.label("—").classes("valor text-3xl font-bold leading-tight")
        pie = ui.label("Pendiente de análisis").classes("text-xs opacity-50")
    return valor, pie


class AnalizadorUI:
    """Construye la página y coordina el escaneo con la vista."""

    def __init__(self) -> None:
        self.raiz: NodoArchivo | None = None
        self.arbol: ui.tree | None = None
        self._construir_barra_controles()
        self._construir_kpis()
        self._construir_paneles()
        self._actualizar_botones_arbol(False)

    # ------------------------------------------------------------------ #
    # Zona 1: controles
    # ------------------------------------------------------------------ #
    def _construir_barra_controles(self) -> None:
        with ui.element("div").classes("hero w-full p-5"):
            with ui.row().classes("w-full items-center gap-3 no-wrap"):
                with ui.element("div").classes("hero-icono"):
                    ui.icon("insights", size="1.8rem")
                with ui.column().classes("gap-0"):
                    ui.label("Analizador de Espacio en Disco").classes(
                        "text-2xl font-bold text-white leading-tight"
                    )
                    ui.label("Recorrido recursivo del sistema de archivos").classes(
                        "text-sm text-white/80"
                    )
                ui.space()
                self.modo_oscuro = ui.dark_mode()
                ui.switch("Modo oscuro").bind_value(self.modo_oscuro, "value")

        with ui.card().classes("panel w-full p-4"):
            with ui.row().classes("w-full items-end gap-3 no-wrap"):
                self.entrada_ruta = (
                    ui.input("Ruta a analizar", value=os.path.expanduser("~"))
                    .props("outlined dense clearable")
                    .classes("grow")
                )
                self.profundidad = (
                    ui.number("Profundidad máx. (0 = sin límite)", value=0, min=0, max=10, step=1)
                    .props("outlined dense")
                    .classes("w-64")
                )
                self.incluir_ocultos = ui.switch("Incluir ocultos", value=False)
                self.spinner = ui.spinner(size="lg").classes("ml-2 text-primary")
                self.spinner.set_visibility(False)
                self.boton = ui.button("Analizar Directorio", icon="search", on_click=self.analizar)
                self.boton.props("unelevated no-caps").classes("btn-acento px-6")

    # ------------------------------------------------------------------ #
    # Zona 2: KPIs
    # ------------------------------------------------------------------ #
    def _construir_kpis(self) -> None:
        with ui.row().classes("w-full gap-3 no-wrap"):
            self.kpi_tamano, self.kpi_tamano_pie = _tarjeta_kpi(
                "Espacio total ocupado", "storage", "indigo"
            )
            self.kpi_archivos, self.kpi_archivos_pie = _tarjeta_kpi(
                "Total de archivos", "description", "cyan"
            )
            self.kpi_carpetas, self.kpi_carpetas_pie = _tarjeta_kpi(
                "Total de subcarpetas", "folder", "amber"
            )

    # ------------------------------------------------------------------ #
    # Zonas 3 y 4: árbol + analítica
    # ------------------------------------------------------------------ #
    def _construir_paneles(self) -> None:
        with ui.row().classes("w-full gap-3 no-wrap items-stretch"):
            with ui.card().classes("panel w-[60%] p-4 gap-2"):
                with ui.row().classes("w-full items-center"):
                    ui.label("Explorador jerárquico").classes("font-semibold text-base")
                    ui.space()
                    self.boton_expandir = ui.button(
                        "Expandir todo", icon="unfold_more", on_click=self.expandir_todo
                    ).props("flat dense no-caps")
                    self.boton_colapsar = ui.button(
                        "Colapsar todo", icon="unfold_less", on_click=self.colapsar_todo
                    ).props("flat dense no-caps")
                self.contenedor_arbol = ui.column().classes("w-full grow zona-arbol")
                with self.contenedor_arbol:
                    ui.label("Sin datos. Inicia un análisis para ver el árbol.").classes(
                        "text-sm opacity-50 p-4"
                    )

            with ui.card().classes("panel w-[40%] p-4 gap-2"):
                self.tabs = ui.tabs().classes("w-full")
                with self.tabs:
                    ui.tab("top", label="Top 10 pesados", icon="leaderboard")
                    ui.tab("tipos", label="Por tipo", icon="donut_large")

                with ui.tab_panels(self.tabs, value="top").classes("w-full grow"):
                    with ui.tab_panel("top"):
                        self.tabla = ui.table(
                            columns=COLUMNAS_TABLA, rows=[], row_key="clave",
                            pagination=10,
                        ).props("flat dense").classes("w-full")
                    with ui.tab_panel("tipos"):
                        self.grafico = ui.echart(
                            {
                                "title": {
                                    "text": "Sin datos",
                                    "left": "center",
                                    "top": "middle",
                                    "textStyle": {"fontSize": 14, "opacity": 0.6},
                                }
                            }
                        ).classes("w-full h-80")

    # ------------------------------------------------------------------ #
    # Acciones
    # ------------------------------------------------------------------ #
    async def analizar(self) -> None:
        ruta = (self.entrada_ruta.value or "").strip().strip('"')
        if not ruta or not os.path.exists(ruta):
            ui.notify("La ruta indicada no existe o está vacía.", type="negative")
            return

        ruta = os.path.abspath(os.path.expanduser(ruta))
        if not os.path.isdir(ruta):
            ui.notify("La ruta debe ser un directorio.", type="warning")
            return

        profundidad = int(self.profundidad.value or 0) or None
        ignorar_ocultos = not bool(self.incluir_ocultos.value)

        self.boton.disable()
        self.spinner.set_visibility(True)
        inicio = time.perf_counter()
        try:
            raiz = await run.io_bound(
                escanear_directorio, ruta, 0, profundidad, ignorar_ocultos
            )
        except Exception as error:  # noqa: BLE001 - se informa al usuario
            ui.notify(f"Error al analizar: {error}", type="negative")
            return
        finally:
            self.boton.enable()
            self.spinner.set_visibility(False)

        duracion = time.perf_counter() - inicio
        self.raiz = raiz
        self._renderizar_arbol(raiz)
        self._actualizar_kpis(raiz, duracion)
        self._actualizar_tabla(raiz)
        self._actualizar_grafico(raiz)
        ui.notify(
            f"Análisis completado en {duracion:.2f} s — {raiz.obtener_tamano_formateado()}",
            type="positive",
        )

    def _renderizar_arbol(self, raiz: NodoArchivo) -> None:
        self.contenedor_arbol.clear()
        with self.contenedor_arbol:
            self.arbol = ui.tree(
                [raiz.a_diccionario_nicegui()],
                node_key="id",
            ).classes("w-full")
        self._actualizar_botones_arbol(True)

    def _actualizar_kpis(self, raiz: NodoArchivo, duracion: float) -> None:
        self.kpi_tamano.set_text(raiz.obtener_tamano_formateado())
        self.kpi_archivos.set_text(f"{raiz.cantidad_archivos:,}")
        self.kpi_carpetas.set_text(f"{raiz.cantidad_carpetas:,}")
        self.kpi_tamano_pie.set_text(raiz.ruta)
        self.kpi_archivos_pie.set_text("Contados recursivamente")
        self.kpi_carpetas_pie.set_text(f"Escaneado en {duracion:.2f} s")

    def _actualizar_tabla(self, raiz: NodoArchivo) -> None:
        total = raiz.tamano_bytes or 1
        filas = []
        for indice, archivo in enumerate(raiz.obtener_top_archivos(10)):
            ruta_relativa = os.path.relpath(archivo.ruta, raiz.ruta)
            filas.append(
                {
                    "clave": f"{indice}-{archivo.ruta}",
                    "nombre": archivo.nombre,
                    "extension": archivo.extension or "—",
                    "peso": archivo.obtener_tamano_formateado(),
                    "porcentaje": f"{archivo.calcular_porcentaje_padre(total):.1f} %",
                    "ruta": ruta_relativa,
                }
            )
        self.tabla.rows = filas
        self.tabla.update()

    def _actualizar_grafico(self, raiz: NodoArchivo) -> None:
        distribucion = raiz.obtener_distribucion_por_extension()
        if not distribucion:
            _aplicar_opciones(
                self.grafico,
                {
                    "title": {
                        "text": "Sin archivos para graficar",
                        "left": "center",
                        "top": "middle",
                        "textStyle": {"fontSize": 14, "opacity": 0.6},
                    }
                },
            )
            return

        principales = list(distribucion.items())[:8]
        resto_bytes = sum(distribucion.values()) - sum(valor for _, valor in principales)
        datos = [{"name": nombre, "value": valor} for nombre, valor in principales]
        if resto_bytes > 0:
            datos.append({"name": "Otros", "value": resto_bytes})

        _aplicar_opciones(self.grafico, {
            "tooltip": {"trigger": "item", "valueFormatter": "{c} B"},
            "legend": {"type": "scroll", "bottom": 0, "textStyle": {"fontSize": 11}},
            "color": PALETA,
            "series": [
                {
                    "type": "pie",
                    "radius": ["42%", "68%"],
                    "center": ["50%", "45%"],
                    "avoidLabelOverlap": True,
                    "itemStyle": {"borderRadius": 6, "borderWidth": 1},
                    "label": {"show": False},
                    "emphasis": {"label": {"show": True, "fontWeight": "bold"}},
                    "data": datos,
                }
            ],
        })

    def expandir_todo(self) -> None:
        if self.arbol:
            self.arbol.expand()

    def colapsar_todo(self) -> None:
        if self.arbol:
            self.arbol.collapse()

    def _actualizar_botones_arbol(self, habilitados: bool) -> None:
        for boton in (self.boton_expandir, self.boton_colapsar):
            if habilitados:
                boton.enable()
            else:
                boton.disable()


def construir_pagina() -> None:
    """Construye la página completa del analizador."""
    aplicar_estilos()
    with ui.column().classes("w-full max-w-[1600px] mx-auto p-4 gap-3"):
        AnalizadorUI()
