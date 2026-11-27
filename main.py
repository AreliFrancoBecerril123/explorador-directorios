"""Punto de entrada de la aplicación NiceGUI."""

from __future__ import annotations
import os
from nicegui import ui

from ui.components import construir_pagina


@ui.page("/")
def pagina_principal() -> None:
    """Registra la página principal del analizador."""
    construir_pagina()


def iniciar() -> None:
    """Arranca el servidor local de la aplicación."""
    ui.run(
        title="Analizador de Disco Recursivo",
        favicon="🗂️",
        reload=False,
        show=True,
        port=int(os.environ.get("PORT", 8080)),
    )


if __name__ == "__main__":
    iniciar()
