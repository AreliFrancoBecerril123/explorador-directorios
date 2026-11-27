"""Tema visual del analizador: colores, iconos y estilos globales."""

from __future__ import annotations

from nicegui import ui

COLOR_CARPETA = "amber"
COLOR_ARCHIVO = "blue-grey"
COLOR_ERROR = "negative"

PALETA = ["#6366f1", "#06b6d4", "#f59e0b", "#ec4899", "#22c55e", "#8b5cf6", "#f97316", "#14b8a6", "#64748b"]

ESTILOS_GLOBALES = """
<style>
  :root {
    --acento: #6366f1;
    --acento-2: #d946ef;
    --superficie: rgba(255, 255, 255, 0.88);
    --borde: rgba(100, 116, 139, 0.22);
  }

  body {
    background:
      radial-gradient(1100px 520px at 8% -12%, rgba(99, 102, 241, 0.20), transparent 62%),
      radial-gradient(900px 480px at 105% -5%, rgba(217, 70, 239, 0.16), transparent 58%),
      radial-gradient(800px 600px at 50% 115%, rgba(6, 182, 212, 0.14), transparent 62%),
      linear-gradient(160deg, #f8fafc 0%, #eef2ff 100%);
    background-attachment: fixed;
    min-height: 100vh;
    font-family: "Segoe UI", system-ui, -apple-system, "Helvetica Neue", Arial, sans-serif;
  }

  .body--dark {
    --superficie: rgba(17, 24, 39, 0.78);
    --borde: rgba(148, 163, 184, 0.18);
    background:
      radial-gradient(1100px 520px at 8% -12%, rgba(99, 102, 241, 0.30), transparent 62%),
      radial-gradient(900px 480px at 105% -5%, rgba(217, 70, 239, 0.22), transparent 58%),
      radial-gradient(800px 600px at 50% 115%, rgba(6, 182, 212, 0.18), transparent 62%),
      linear-gradient(160deg, #0b1120 0%, #111827 100%);
    background-attachment: fixed;
  }

  /* ------------------------------ Cabecera ------------------------------ */
  .hero {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    background: linear-gradient(120deg, #4f46e5 0%, #7c3aed 48%, #db2777 100%);
    box-shadow: 0 22px 48px -18px rgba(79, 70, 229, 0.65);
  }
  .hero::before,
  .hero::after {
    content: "";
    position: absolute;
    border-radius: 50%;
    pointer-events: none;
  }
  .hero::before {
    width: 320px;
    height: 320px;
    top: -180px;
    right: 12%;
    background: rgba(255, 255, 255, 0.18);
  }
  .hero::after {
    width: 220px;
    height: 220px;
    bottom: -150px;
    left: 8%;
    background: rgba(255, 255, 255, 0.12);
  }
  .hero-icono {
    display: grid;
    place-items: center;
    width: 3.2rem;
    height: 3.2rem;
    border-radius: 18px;
    color: #fff;
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.38);
    backdrop-filter: blur(6px);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35);
  }
  .hero .q-switch__label {
    color: #fff !important;
    opacity: 0.92;
  }

  /* --------------------------- Tarjetas base ---------------------------- */
  .panel {
    border-radius: 18px !important;
    background: var(--superficie) !important;
    border: 1px solid var(--borde);
    backdrop-filter: blur(10px);
    box-shadow: 0 24px 60px -40px rgba(15, 23, 42, 0.55);
  }

  /* ------------------------------- KPIs -------------------------------- */
  .kpi {
    position: relative;
    overflow: hidden;
    border-radius: 18px !important;
    background: var(--superficie) !important;
    border: 1px solid var(--borde);
    backdrop-filter: blur(10px);
    box-shadow: 0 18px 40px -32px rgba(15, 23, 42, 0.6);
    transition: transform 0.18s ease, box-shadow 0.18s ease;
  }
  .kpi::before {
    content: "";
    position: absolute;
    inset: 0 auto 0 0;
    width: 4px;
    background: linear-gradient(180deg, var(--kpi-1), var(--kpi-2));
  }
  .kpi:hover {
    transform: translateY(-3px);
    box-shadow: 0 26px 50px -28px rgba(15, 23, 42, 0.5);
  }
  .kpi-icono {
    display: grid;
    place-items: center;
    width: 2.9rem;
    height: 2.9rem;
    border-radius: 14px;
    color: #fff;
    background: linear-gradient(135deg, var(--kpi-1), var(--kpi-2));
    box-shadow: 0 10px 22px -12px var(--kpi-1);
  }
  .kpi-indigo { --kpi-1: #6366f1; --kpi-2: #8b5cf6; }
  .kpi-cyan   { --kpi-1: #06b6d4; --kpi-2: #22d3ee; }
  .kpi-amber  { --kpi-1: #f59e0b; --kpi-2: #f97316; }
  .kpi-indigo .valor { color: #4f46e5; }
  .kpi-cyan   .valor { color: #0891b2; }
  .kpi-amber  .valor { color: #d97706; }
  .body--dark .kpi-indigo .valor { color: #a5b4fc; }
  .body--dark .kpi-cyan   .valor { color: #67e8f9; }
  .body--dark .kpi-amber  .valor { color: #fcd34d; }

  /* ------------------------------ Botón -------------------------------- */
  .btn-acento {
    background: linear-gradient(120deg, var(--acento) 0%, var(--acento-2) 100%) !important;
    color: #fff !important;
    border-radius: 12px !important;
    font-weight: 600;
    letter-spacing: 0.01em;
    box-shadow: 0 14px 30px -14px rgba(124, 58, 237, 0.75);
    transition: transform 0.15s ease, box-shadow 0.15s ease, filter 0.15s ease;
  }
  .btn-acento:hover {
    filter: brightness(1.06);
    transform: translateY(-1px);
    box-shadow: 0 18px 34px -12px rgba(124, 58, 237, 0.8);
  }

  /* --------------------------- Paneles y tabs -------------------------- */
  .panel .q-tab {
    border-radius: 10px;
    min-height: 38px;
  }
  .panel .q-tab--active {
    background: rgba(99, 102, 241, 0.14);
  }
  .panel .q-tab--active .q-tab__label {
    color: #4f46e5;
    font-weight: 600;
  }
  .body--dark .panel .q-tab--active .q-tab__label {
    color: #a5b4fc;
  }
  .panel .q-tab__indicator {
    display: none;
  }
  .panel .q-table__container,
  .panel .q-table,
  .panel .q-tab-panels {
    background: transparent !important;
  }
  .panel .q-table thead tr {
    background: rgba(99, 102, 241, 0.08);
  }

  /* -------------------------------- Árbol ------------------------------ */
  .zona-arbol,
  .zona-detalle {
    overflow: auto;
    max-height: calc(100vh - 340px);
  }
  .q-tree__node-header {
    padding: 3px 6px;
    border-radius: 8px;
    transition: background-color 0.12s ease;
  }
  .q-tree__node-header:hover {
    background: rgba(99, 102, 241, 0.10);
  }
  .q-tree__node--selected > .q-tree__node-header {
    background: rgba(99, 102, 241, 0.16);
  }

  /* ----------------------------- Scrollbars ---------------------------- */
  .zona-arbol::-webkit-scrollbar,
  .zona-detalle::-webkit-scrollbar,
  .q-table__middle::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }
  .zona-arbol::-webkit-scrollbar-thumb,
  .zona-detalle::-webkit-scrollbar-thumb,
  .q-table__middle::-webkit-scrollbar-thumb {
    background: rgba(99, 102, 241, 0.35);
    border-radius: 999px;
  }
</style>
"""


def aplicar_estilos() -> None:
    """Inyecta los estilos globales en la página actual."""
    ui.add_head_html(ESTILOS_GLOBALES)
