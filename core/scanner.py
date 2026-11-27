"""Escaneo recursivo del sistema de archivos.

Demuestra el uso productivo de la recursión sobre un árbol real: acumula
métricas de abajo hacia arriba (bottom-up), previene ciclos por enlaces
simbólicos y tolera directorios sin permisos de lectura.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

from core.models import NodoArchivo


def _formatear_fecha(timestamp: float) -> str:
    """Convierte un timestamp POSIX a una fecha legible."""
    return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")


def _medir_sin_expandir(ruta: str, ignorar_ocultos: bool) -> tuple[int, int, int]:
    """Calcula (bytes, archivos, carpetas) sin construir hijos en memoria.

    Se usa al alcanzar el límite de profundidad para no perder las métricas
    totales. Recorre de forma iterativa y jamás sigue enlaces simbólicos.
    """
    total_bytes = total_archivos = total_carpetas = 0
    pila: list[str] = [ruta]

    while pila:
        actual = pila.pop()
        try:
            with os.scandir(actual) as entradas:
                for entrada in entradas:
                    if ignorar_ocultos and entrada.name.startswith("."):
                        continue
                    try:
                        if entrada.is_symlink():
                            continue
                        if entrada.is_dir(follow_symlinks=False):
                            total_carpetas += 1
                            pila.append(entrada.path)
                        elif entrada.is_file(follow_symlinks=False):
                            total_archivos += 1
                            total_bytes += entrada.stat(follow_symlinks=False).st_size
                    except OSError:
                        continue
        except OSError:
            continue

    return total_bytes, total_archivos, total_carpetas


def escanear_directorio(
    ruta: str,
    profundidad_actual: int = 0,
    profundidad_max: int | None = None,
    ignorar_ocultos: bool = False,
) -> NodoArchivo:
    """Construye recursivamente el árbol de un directorio o archivo.

    Casos borde:
        * Enlaces simbólicos: se registran con tamaño 0 y **no** se recorren,
          evitando bucles infinitos.
        * ``PermissionError``/``OSError``: el nodo queda marcado con
          ``error_acceso=True`` en lugar de propagar la excepción.
        * ``profundidad_max``: al alcanzarla se calculan las métricas con
          ``_medir_sin_expandir`` y no se crean hijos.

    Caso base:
        La ruta es un archivo: se devuelve una hoja con sus metadatos.

    Paso recursivo:
        La ruta es un directorio: se recorre con ``os.scandir`` y cada
        entrada se procesa llamando a esta misma función con
        ``profundidad_actual + 1``; luego se acumulan las métricas de los
        hijos y se ordenan por tamaño descendente.
    """
    nombre = Path(ruta).name or ruta
    limite_alcanzado = (
        profundidad_max is not None
        and profundidad_max > 0
        and profundidad_actual >= profundidad_max
    )

    # --- Prevención de bucles: no seguir enlaces simbólicos ------------ #
    if os.path.islink(ruta):
        return NodoArchivo(
            nombre=nombre,
            ruta=str(ruta),
            es_directorio=os.path.isdir(ruta),
            es_enlace_simbolico=True,
        )

    try:
        info = os.stat(ruta)
    except (PermissionError, OSError):
        return NodoArchivo(
            nombre=nombre,
            ruta=str(ruta),
            es_directorio=False,
            error_acceso=True,
        )

    # --- Caso base 1: es un archivo ----------------------------------- #
    if not Path(ruta).is_dir():
        return NodoArchivo(
            nombre=nombre,
            ruta=str(ruta),
            es_directorio=False,
            tamano_bytes=info.st_size,
            cantidad_archivos=1,
            fecha_modificacion=_formatear_fecha(info.st_mtime),
            extension=Path(ruta).suffix.lower(),
        )

    nodo = NodoArchivo(
        nombre=nombre,
        ruta=str(ruta),
        es_directorio=True,
        fecha_modificacion=_formatear_fecha(info.st_mtime),
    )

    # --- Caso base 2: límite de profundidad --------------------------- #
    if limite_alcanzado:
        if not os.access(ruta, os.R_OK):
            nodo.error_acceso = True
            return nodo
        bytes_totales, archivos, carpetas = _medir_sin_expandir(ruta, ignorar_ocultos)
        nodo.tamano_bytes = bytes_totales
        nodo.cantidad_archivos = archivos
        nodo.cantidad_carpetas = carpetas
        nodo.nombre = f"{nodo.nombre} …"
        return nodo

    # --- Paso recursivo: recorrer el directorio ----------------------- #
    try:
        with os.scandir(ruta) as entradas:
            lista_entradas = list(entradas)
    except (PermissionError, OSError):
        nodo.error_acceso = True
        return nodo

    for entrada in lista_entradas:
        if ignorar_ocultos and entrada.name.startswith("."):
            continue

        try:
            hijo = escanear_directorio(
                entrada.path,
                profundidad_actual + 1,
                profundidad_max,
                ignorar_ocultos,
            )
        except (PermissionError, OSError):
            hijo = NodoArchivo(
                nombre=entrada.name,
                ruta=entrada.path,
                es_directorio=entrada.is_dir(follow_symlinks=False),
                error_acceso=True,
            )

        nodo.hijos.append(hijo)
        nodo.tamano_bytes += hijo.tamano_bytes
        nodo.cantidad_archivos += hijo.cantidad_archivos
        nodo.cantidad_carpetas += (
            (1 + hijo.cantidad_carpetas) if hijo.es_directorio else 0
        )

    nodo.hijos.sort(key=lambda item: item.tamano_bytes, reverse=True)
    return nodo


def _imprimir_arbol(nodo: NodoArchivo, prefijo: str = "", nivel: int = 0) -> None:
    """Impresión recursiva del árbol resumido para la demo de consola."""
    etiqueta = f"[{nodo.obtener_tamano_formateado()}] {nodo.nombre}"
    if nodo.error_acceso:
        etiqueta += " (sin acceso)"
    if nodo.es_enlace_simbolico:
        etiqueta += " (enlace simbólico)"
    if nivel:
        print(f"{prefijo}{etiqueta}")

    if nivel >= 2:
        resto = len(nodo.hijos)
        if resto:
            print(f"{prefijo}    … {resto} elementos más")
        return

    for hijo in nodo.hijos[:5]:
        _imprimir_arbol(hijo, prefijo + "    ", nivel + 1)


if __name__ == "__main__":
    objetivo = os.path.abspath(".")
    raiz = escanear_directorio(objetivo, ignorar_ocultos=True)

    print(f"\nÁrbol resumido de: {objetivo}\n")
    _imprimir_arbol(raiz)

    print(f"\nPeso total: {raiz.obtener_tamano_formateado()}")
    print(f"Archivos: {raiz.cantidad_archivos:,} | Carpetas: {raiz.cantidad_carpetas:,}")

    print("\nTop 5 archivos más pesados:")
    for posicion, archivo in enumerate(raiz.obtener_top_archivos(5), start=1):
        print(
            f"  {posicion}. {archivo.obtener_tamano_formateado():>10}  "
            f"{archivo.ruta}"
        )
