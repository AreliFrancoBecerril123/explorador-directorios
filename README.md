# Analizador de Espacio en Disco (Recursivo)

Aplicación de escritorio local construida con **Python 3.10+** y **NiceGUI** para
inspeccionar, analizar y visualizar el uso de almacenamiento de cualquier
directorio del sistema operativo.

El núcleo demuestra recursividad real sobre el árbol del sistema de archivos:
acumula pesos de abajo hacia arriba, evita bucles infinitos por enlaces
simbólicos, tolera directorios sin permisos y mantiene la interfaz fluida con
escaneo en un hilo aparte.

## Estructura

```text
.
├── requirements.txt
├── README.md
├── main.py                 # Punto de entrada NiceGUI
├── app.py                  # Lanzador alternativo
├── core/
│   ├── models.py           # NodoArchivo (Composite) y métodos recursivos
│   └── scanner.py          # escaneo recursivo y casos borde + demo de consola
└── ui/
    ├── components.py       # barra de controles, KPIs, árbol, tabla y gráfico
    └── theme.py            # colores y estilos globales
```

## Instalación

```bash
python -m venv .venv
# Windows (Git Bash)
source .venv/Scripts/activate
# Linux / macOS
# source .venv/bin/activate

pip install -r requirements.txt
```

## Uso

```bash
python main.py          # abre http://localhost:8080
# o bien
python app.py
```

1. Escribe o pega la ruta a analizar (por defecto tu carpeta de usuario).
2. Ajusta la profundidad máxima (`0` = sin límite) y decide si incluir ocultos.
3. Pulsa **Analizar Directorio**. Mientras escanea, el botón se deshabilita y
   aparece un indicador de carga.
4. Explora el árbol, expande/colapsa todo, revisa el Top 10 de archivos pesados
   y la distribución por extensión en la pestaña **Por tipo**.
5. Activa **Modo oscuro** desde la barra superior.

### Demo del núcleo por consola

```bash
python -m core.scanner
```

Imprime el árbol resumido, el peso total, los contadores y el Top 5 de archivos
más pesados del directorio actual.

## Notas de implementación

- **Caso base** de `escanear_directorio`: la ruta es un archivo (se devuelve una
  hoja con sus metadatos) o se alcanzó `profundidad_max` (se calculan métricas
  ligeras sin crear hijos).
- **Paso recursivo**: cada entrada del directorio se escanea con
  `profundidad_actual + 1` y luego se acumulan tamaño, archivos y carpetas
  hacia el padre.
- Los enlaces simbólicos se registran con tamaño `0` y nunca se recorren.
- `PermissionError`/`OSError` marcan el nodo con `error_acceso` (icono de
  candado en rojo) en lugar de romper la aplicación.
- `NodoArchivo.a_diccionario_nicegui`, `obtener_top_archivos` y
  `obtener_distribucion_por_extension` son recursivos y documentan su caso base.
