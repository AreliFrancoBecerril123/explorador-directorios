# Especificaciones Técnicas del Proyecto: Analizador de Espacio en Disco (Recursivo)

## 1. Visión General y Propósito
Desarrollar una aplicación de escritorio/web local utilizando **Python 3.10+** y **NiceGUI** que permita inspeccionar, analizar y visualizar el uso de almacenamiento de cualquier directorio del sistema operativo. 

El núcleo del proyecto demostrará el uso **real, eficiente y seguro de la recursividad** sobre estructuras de datos en árbol (el sistema de archivos), resolviendo problemas reales como acumulación de pesos en subniveles, manejo de enlaces simbólicos (bucles infinitos), restricciones de permisos y renderizado asíncrono en interfaces modernas.

---

## 2. Stack Tecnológico y Dependencias
* **Lenguaje:** Python 3.10 o superior (uso estricto de `typing` y `dataclasses`).
* **Framework UI:** `nicegui` (v1.4+ o v2.0+) para interfaz reactiva basada en Vue/Quasar.
* **Librerías Estándar de Python:**
  * `pathlib` y `os`: Manipulación multiplataforma de rutas y metadatos (`stat`).
  * `dataclasses`: Definición limpia de modelos de datos.
  * `asyncio`: Ejecución no bloqueante de tareas pesadas de I/O.
  * `datetime`: Formateo de fechas de última modificación.

### Estructura de Archivos del Repositorio
```text
analizador-recursivo/
├── requirements.txt        # Dependencias (nicegui)
├── README.md               # Documentación de instalación y uso
├── core/
│   ├── __init__.py
│   ├── models.py           # Clase NodoArchivo y métodos recursivos de transformación
│   └── scanner.py          # Lógica pura de escaneo recursivo y algoritmos de búsqueda
├── ui/
│   ├── __init__.py
│   ├── components.py       # Tarjetas KPI, árbol interactivo, tabla de archivos pesados
│   └── theme.py            # Configuración de colores, estilos e iconos
└── main.py                 # Punto de entrada de la aplicación NiceGUI
```

---

## 3. Arquitectura de Objetos y Modelos de Datos (`core/models.py`)

El sistema implementa el **Patrón de Diseño Composite**, permitiendo tratar de manera uniforme a los archivos individuales (hojas) y a los directorios (nodos compuestos).

### Clase `NodoArchivo`
```python
@dataclass
class NodoArchivo:
    nombre: str
    ruta: str
    es_directorio: bool
    tamano_bytes: int = 0
    cantidad_archivos: int = 0
    cantidad_carpetas: int = 0
    fecha_modificacion: str = ""
    extension: str = ""
    hijos: list['NodoArchivo'] = field(default_factory=list)
    error_acceso: bool = False
    es_enlace_simbolico: bool = False
```

#### Métodos Obligatorios de `NodoArchivo`:
1. **`obtener_tamano_formateado() -> str`**:
   * Convierte `tamano_bytes` a formato legible humano (`B`, `KB`, `MB`, `GB`, `TB`) con 2 decimales.
2. **`calcular_porcentaje_padre(tamano_padre: int) -> float`**:
   * Calcula qué porcentaje del espacio de su carpeta contenedora ocupa este nodo (útil para barras de progreso visuales).
3. **`a_diccionario_nicegui(tamano_padre: int = None) -> dict`** *(Método Recursivo)*:
   * Transforma el objeto y toda su descendencia al esquema exacto requerido por `ui.tree` de NiceGUI:
     ```python
     {
         'id': self.ruta,
         'label': f"{self.nombre} — {self.obtener_tamano_formateado()}",
         'icon': 'folder' if self.es_directorio else 'insert_drive_file',
         'color': 'amber' if self.es_directorio else 'blue-grey',
         'children': [hijo.a_diccionario_nicegui(self.tamano_bytes) for hijo in self.hijos]
     }
     ```
4. **`obtener_top_archivos(limite: int = 10) -> list['NodoArchivo']`** *(Método Recursivo de Aplanamiento)*:
   * Recorre recursivamente el árbol, recolecta únicamente los nodos donde `es_directorio == False`, los ordena descendentemente por `tamano_bytes` y retorna los primeros `N` elementos.

---

## 4. Algoritmos Recursivos y Manejo de Casos Borde (`core/scanner.py`)

### Función Principal: `escanear_directorio`
```python
def escanear_directorio(
    ruta: str, 
    profundidad_actual: int = 0, 
    profundidad_max: int | None = None,
    ignorar_ocultos: bool = False
) -> NodoArchivo:
```

#### Flujo Lógico y Reglas de Recursión:
1. **Prevención de Bucles Infinitos (Caso Borde Crítico):**
   * Verificar con `os.path.islink(ruta)`. Si es un enlace simbólico (symlink/junction), **no** entrar recursivamente; marcar `es_enlace_simbolico = True` y retornar el nodo con tamaño `0` para evitar ciclos infinitos en el sistema de archivos.
2. **Caso Base 1 — Es un Archivo:**
   * Obtener metadatos mediante `os.stat(ruta)`.
   * Retornar `NodoArchivo` con `es_directorio=False`, `tamano_bytes=stat.st_size`, `cantidad_archivos=1`, `extension=Path(ruta).suffix.lower()`, e `hijos=[]`.
3. **Caso Base 2 — Límite de Profundidad Alcanzado:**
   * Si `profundidad_max is not None` y `profundidad_actual >= profundidad_max`:
   * Detener la expansión visual de hijos, pero opcionalmente calcular el tamaño ligero o marcar el nodo como truncado (`...`).
4. **Paso Recursivo — Es un Directorio:**
   * Envolver la lectura (`os.scandir(ruta)`) en un bloque `try...except (PermissionError, OSError)` para manejar carpetas protegidas del sistema operativo sin que la aplicación colapse (marcando `error_acceso = True`).
   * Por cada entrada válida en el directorio:
     * Si `ignorar_ocultos` es `True` y el nombre empieza con `.`, omitir.
     * Invocar `hijo = escanear_directorio(entrada.path, profundidad_actual + 1, profundidad_max, ignorar_ocultos)`.
     * Agregar `hijo` a `nodo_actual.hijos`.
     * Acumular métricas hacia arriba (Bottom-Up):
       * `nodo_actual.tamano_bytes += hijo.tamano_bytes`
       * `nodo_actual.cantidad_archivos += hijo.cantidad_archivos`
       * `nodo_actual.cantidad_carpetas += (1 + hijo.cantidad_carpetas) if hijo.es_directorio else 0`
   * **Ordenamiento:** Ordenar `nodo_actual.hijos` en orden descendente por `tamano_bytes` (`key=lambda x: x.tamano_bytes, reverse=True`).
   * Retornar `nodo_actual`.

---

## 5. Especificaciones de la Interfaz de Usuario (`NiceGUI`)

La interfaz debe seguir un diseño moderno, limpio (modo oscuro opcional) y responsivo, dividido en 4 zonas principales:

### Zona 1: Barra de Herramientas y Controles (`Header / Card Superior`)
* **Input de Ruta (`ui.input`):** Ruta a escanear (inicializada con `os.path.expanduser("~")` o directorio actual).
* **Control de Profundidad (`ui.number`):** Selector numérico (ej. `0` = sin límite, `1..10` = niveles máximos).
* **Switch de Archivos Ocultos (`ui.switch`):** Permite incluir o excluir carpetas como `.git`, `.venv`, `node_modules`.
* **Botón de Acción (`ui.button`):** *"Analizar Directorio"*. Debe deshabilitarse mientras escanea y ejecutar la función usando `await run.io_bound(escanear_directorio, ...)` para evitar congelar el hilo principal de la UI.

### Zona 2: Panel de Resumen (KPI Cards)
Tres tarjetas horizontales (`ui.row` con `ui.card`) que se actualizan tras cada escaneo:
1. **Espacio Total Ocupado:** Peso formateado (ej. `14.82 GB`).
2. **Total de Archivos:** Contador numérico con separador de miles.
3. **Total de Subcarpetas:** Contador numérico y tiempo que tardó el escaneo en segundos.

### Zona 3: Explorador Jerárquico (`ui.tree`)
* Ubicado en la columna izquierda (60% del ancho).
* Renderiza el diccionario generado por `raiz.a_diccionario_nicegui()`.
* Incluye botones rápidos para **"Expandir Todo"** y **"Colapsar Todo"**.
* Iconos dinámicos según tipo y alertas visuales (icono rojo) si `error_acceso == True`.

### Zona 4: Panel de Análisis Detallado (`ui.tabs`)
* Ubicado en la columna derecha (40% del ancho) con dos pestañas:
  * **Pestaña 1 — Top 10 Archivos Más Pesados (`ui.table`):** Muestra nombre, extensión, peso y ruta relativa de los archivos más grandes detectados recursivamente.
  * **Pestaña 2 — Distribución por Tipo de Archivo (`ui.echart`):** Gráfica de dona/pastel generada a partir de una función recursiva que agrupa los bytes totales por extensión (`.mp4`, `.zip`, `.py`, `.pdf`, etc.).

---

## 6. Guía de Prompts por Fases para el Agente de IA

Copia y entrega estas instrucciones secuenciales a tu agente de desarrollo para construir el proyecto de forma controlada y libre de errores:

> ### Prompt Inicial (Configuración y Fase 1: Núcleo Recursivo)
> "Actúa como un Arquitecto de Software Senior en Python. Vamos a construir el proyecto descrito en este archivo `especificaciones_proyecto.md` de manera incremental, limpia y modular.
> 
> **Reglas estrictas:**
> - Utiliza Type Hints en todas las funciones y métodos.
> - Documenta con docstrings claros dónde se encuentra el **Caso Base** y el **Paso Recursivo** en cada función recursiva.
> - No avances a la siguiente fase hasta que yo valide la actual.
> 
> **Tarea Actual — Fase 1:**
> Crea únicamente la estructura de carpetas, el archivo `requirements.txt`, `core/models.py` (con la clase `NodoArchivo` y sus métodos recursivos) y `core/scanner.py` (con la función `escanear_directorio` manejando symlinks, `PermissionError` y límite de profundidad). Al final de `scanner.py`, incluye un bloque `if __name__ == '__main__':` que escanee el directorio actual e imprima en consola el árbol resumido, el peso total y el Top 5 de archivos más pesados para que pueda probarlo."

> ### Prompt Fase 2 (Interfaz Base Asíncrona con NiceGUI)
> "La Fase 1 funciona correctamente. Ahora implementemos la **Fase 2**:
> Crea `main.py` y `ui/components.py` utilizando NiceGUI. Implementa la barra superior con el input de ruta, selector de profundidad y el switch de ocultos. Conecta el botón de escaneo utilizando `await run.io_bound(...)` junto con un indicador de carga (`ui.spinner`), renderizando las tarjetas KPI y el componente `ui.tree` interactivo."

> ### Prompt Fase 3 (Analítica Avanzada y Pulido Visual)
> "La interfaz base ya carga el árbol correctamente. Ahora implementemos la **Fase 3**:
> Agrega el panel derecho con pestañas (`ui.tabs`) que incluya:
> 1. La tabla `ui.table` con el Top 10 de archivos más pesados.
> 2. Una función recursiva en `core/models.py` que agrupe el peso total por extensión de archivo y lo visualice en un gráfico de dona usando `ui.echart`.
> 3. Agrega un interruptor de Modo Oscuro (`ui.dark_mode`) y notificaciones (`ui.notify`) al finalizar cada escaneo."