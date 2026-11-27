"""Modelos de datos del analizador de disco.

Implementa el patrón Composite: hojas (archivos) y nodos compuestos
(carpetas) exponen la misma interfaz para calcular métricas, generar el
esquema de árbol de NiceGUI y recolectar estadísticas.
"""

from __future__ import annotations

from dataclasses import dataclass, field

UNIDADES: tuple[str, ...] = ("B", "KB", "MB", "GB", "TB")


@dataclass
class NodoArchivo:
    """Nodo de un árbol de sistema de archivos (Composite)."""

    nombre: str
    ruta: str
    es_directorio: bool
    tamano_bytes: int = 0
    cantidad_archivos: int = 0
    cantidad_carpetas: int = 0
    fecha_modificacion: str = ""
    extension: str = ""
    hijos: list["NodoArchivo"] = field(default_factory=list)
    error_acceso: bool = False
    es_enlace_simbolico: bool = False

    # ------------------------------------------------------------------ #
    # Métricas básicas
    # ------------------------------------------------------------------ #
    def obtener_tamano_formateado(self) -> str:
        """Devuelve ``tamano_bytes`` en unidades legibles con 2 decimales."""
        tamano = float(self.tamano_bytes)
        for unidad in UNIDADES:
            if tamano < 1024 or unidad == UNIDADES[-1]:
                return f"{tamano:.2f} {unidad}"
            tamano /= 1024
        return f"{tamano:.2f} TB"

    def calcular_porcentaje_padre(self, tamano_padre: int) -> float:
        """Porcentaje del peso del padre que ocupa este nodo (0 a 100)."""
        if tamano_padre <= 0:
            return 0.0
        return round((self.tamano_bytes / tamano_padre) * 100, 2)

    # ------------------------------------------------------------------ #
    # Transformación recursiva a esquema de NiceGUI
    # ------------------------------------------------------------------ #
    def a_diccionario_nicegui(self, tamano_padre: int | None = None) -> dict:
        """Serializa el nodo y su descendencia al esquema de ``ui.tree``.

        Caso base: nodo hoja (sin hijos) -> se agrega el diccionario y la
        recursión termina en la comprensión de lista.
        Paso recursivo: cada hijo llama a este mismo método con su peso
        como ``tamano_padre``.
        """
        if self.error_acceso:
            icono, color = "lock", "negative"
        elif self.es_enlace_simbolico:
            icono, color = "link", "purple"
        elif self.es_directorio:
            icono, color = "folder", "amber"
        else:
            icono, color = "insert_drive_file", "blue-grey"

        porcentaje = self.calcular_porcentaje_padre(tamano_padre or 0)
        etiqueta = f"{self.nombre} — {self.obtener_tamano_formateado()}"
        if tamano_padre:
            etiqueta += f" ({porcentaje:.1f}%)"

        return {
            "id": self.ruta,
            "label": etiqueta,
            "icon": icono,
            "color": color,
            "children": [
                hijo.a_diccionario_nicegui(self.tamano_bytes) for hijo in self.hijos
            ],
        }

    # ------------------------------------------------------------------ #
    # Aplanamiento recursivo
    # ------------------------------------------------------------------ #
    def _recolectar_archivos(self, acumulado: list["NodoArchivo"]) -> None:
        """Recorre el árbol en profundidad acumulando solo archivos.

        Caso base: ``es_directorio == False`` -> se agrega el nodo y no hay
        más recursión en esa rama.
        Paso recursivo: se desciende por cada hijo.
        """
        if not self.es_directorio:
            acumulado.append(self)
            return
        for hijo in self.hijos:
            hijo._recolectar_archivos(acumulado)

    def obtener_top_archivos(self, limite: int = 10) -> list["NodoArchivo"]:
        """Retorna los ``limite`` archivos más pesados del subárbol."""
        archivos: list[NodoArchivo] = []
        self._recolectar_archivos(archivos)
        archivos.sort(key=lambda nodo: nodo.tamano_bytes, reverse=True)
        return archivos[:limite]

    # ------------------------------------------------------------------ #
    # Agrupación recursiva por extensión
    # ------------------------------------------------------------------ #
    def _acumular_extensiones(self, acumulado: dict[str, int]) -> None:
        """Suma bytes por extensión en todo el subárbol.

        Caso base: nodo archivo -> se suma su tamaño y la rama termina.
        Paso recursivo: se procesa cada hijo de un directorio.
        """
        if self.es_directorio:
            for hijo in self.hijos:
                hijo._acumular_extensiones(acumulado)
            return

        clave = self.extension or "(sin extensión)"
        acumulado[clave] = acumulado.get(clave, 0) + self.tamano_bytes

    def obtener_distribucion_por_extension(self) -> dict[str, int]:
        """Devuelve ``{extensión: bytes_totales}`` de forma recursiva."""
        acumulado: dict[str, int] = {}
        self._acumular_extensiones(acumulado)
        return dict(sorted(acumulado.items(), key=lambda item: item[1], reverse=True))
