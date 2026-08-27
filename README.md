# youtube-subtitle-text-separator

Separador inteligente de texto para traducción. Aplicación de escritorio con interfaz gráfica (PyQt6) diseñada para procesar archivos de subtítulos SRT (YouTube, JDownloader) y textos generales, limpiarlos y dividirlos en partes más pequeñas.

## Qué hace

- **Limpia archivos SRT**: elimina números de índice y marcas de tiempo, y une líneas consecutivas del subtítulo en bloques de texto coherentes.
- **Reconstruye párrafos**: respeta diálogos marcados con `>>` o `- `, marcas especiales como `[Music]` y encabezados detectados automáticamente.
- **Divide el texto en partes**: separa el texto limpio en archivos más pequeños según un límite configurable de palabras (por defecto 1800), ideal para traducción por lotes.
- **Une partes**: recompone los archivos de partes generados previamente en un solo archivo unido.
- **Genera un índice**: crea un archivo `_indice.txt` con el detalle de cada parte generada.

## Requisitos

- Python 3.10 o superior
- PyQt6

## Instalación en Linux

### 1. Instalar Python y pip (si no están instalados)

```bash
# Debian / Ubuntu
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Fedora
sudo dnf install python3 python3-pip

# Arch Linux
sudo pacman -S python python-pip
```

### 2. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/youtube-subtitle-text-separator.git
cd youtube-subtitle-text-separator
```

### 3. Instalar dependencias

**Opción A — Con entorno virtual (recomendado):**

```bash
python3 -m venv venv
source venv/bin/activate
pip install PyQt6
```

**Opción B — Sin entorno virtual (instalación global):**

```bash
pip install --user PyQt6
```

> **Nota:** con `--user` las dependencias se instalan solo para tu usuario, sin permisos de administrador. Si usas una distribución que separa `pip` y `pip3`, asegúrate de usar `pip3`.

### 4. Ejecutar la aplicación

```bash
# Con entorno virtual (activar primero si no lo está)
python3 text_separator.py

# Sin entorno virtual
python3 text_separator.py
```

## Uso

1. **Seleccionar archivo de entrada**: haz clic en "Examinar..." y elige un archivo `.txt` o `.srt`.
2. **Elegir carpeta de salida**: selecciona la carpeta donde se guardarán los archivos resultantes.
3. **Configurar opciones**:
   - **Máximo de palabras por archivo**: define cuántas palabras como máximo tendrá cada parte (por defecto 1800).
   - **Prefijo para los archivos**: nombre base de los archivos generados (por defecto `parte`).
   - **Limpiar primero el archivo SRT**: marca esta casilla si el archivo de entrada es un `.srt` (recomendado).
4. **Acciones disponibles**:
   - **Vista previa**: muestra una vista previa del resultado sin guardar archivos.
   - **Procesar y guardar**: genera las partes y las guarda como archivos `.txt` en la carpeta de salida.
   - **Guardar texto limpio**: guarda solo el texto limpio (sin dividir en partes).
   - **Unir partes**: une los archivos de partes previamente generados en un solo archivo `_unido.txt`.
   - **Limpiar**: borra todos los campos y reinicia la interfaz.

## Archivos generados

Si el prefijo es `parte` (por defecto), se generan:

| Archivo | Contenido |
|---|---|
| `parte_limpio.txt` | Texto limpio sin números ni tiempos |
| `parte_001.txt` | Primera parte del texto |
| `parte_002.txt` | Segunda parte del texto |
| ... | ... |
| `parte_indice.txt` | Índice con el nombre y cantidad de palabras de cada parte |
| `parte_unido.txt` | Todos los archivos de partes reunidos (solo al usar "Unir partes") |
