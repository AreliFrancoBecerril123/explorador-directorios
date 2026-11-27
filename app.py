"""Lanzador alternativo: ``python app.py`` equivale a ``python main.py``."""

from __future__ import annotations

from main import iniciar

if __name__ in {"__main__", "__mp_main__"}:
    iniciar()
