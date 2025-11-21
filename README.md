# Color Extractor 🎨

Extractor automático de colores de productos de celulares usando IA local (Qwen 3.5B).

## 🚀 Características

- Extrae colores de nombres de productos en español e inglés
- Traduce colores automáticamente al inglés
- Detecta colores parciales o mal escritos (azu → Blue, ros → Pink, etc.)
- Preserva adjetivos completos (Midnight Black, Ice Blue, etc.)
- Procesamiento local con modelos GGUF (sin necesidad de API)
- Respaldo automático cada 100 filas

## 📋 Requisitos

- Python 3.8+
- 8GB+ RAM
- Procesador multi-core (recomendado i5 o superior)

## 🔧 Instalación

1. Clona el repositorio:
```bash
git clone https://github.com/cvazzz/Color-Extractor.git
cd Color-Extractor
```

2. Crea y activa el entorno virtual:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

3. Instala las dependencias:
```bash
pip install -r requirements.txt
```

4. Descarga el modelo GGUF:
   - Descarga `Qwen3-8B-Q4_K_M.gguf` (o similar)
   - Colócalo en la carpeta del proyecto

## 📖 Uso

1. Coloca tu archivo Excel con los productos en `C:\Users\User\Downloads\Model_color.xlsx`
2. Asegúrate de que la columna de productos esté en la posición 3 (índice 2)
3. Ejecuta el script:

```bash
python extract_colors.py
```

4. Los resultados se guardan en:
   - `Model_color_RESPALDO_AUTO.xlsx` (respaldo cada 100 filas)
   - `Model_color_FINAL.xlsx` (resultado final)

## ⚙️ Configuración

Puedes ajustar las rutas en `extract_colors.py`:

```python
MODELO_GGUF_PATH = r"ruta\a\tu\modelo.gguf"
ARCHIVO_ENTRADA = r"ruta\a\tu\excel.xlsx"
col_idx = 2  # Índice de la columna (0-based)
```

## 📊 Formato de Entrada

El Excel debe tener al menos 3 columnas. Ejemplo:

| ID | Marca | Producto | ... |
|----|-------|----------|-----|
| 1  | Samsung | GALAXY S24 NEGRO 256GB | ... |
| 2  | Apple | IPHONE 15 PRO MAX AZUL TITANIO | ... |

## 🎯 Ejemplos de Extracción

```
"SAMSUNG GALAXY S24 NEGRO 256GB 5G"           → Black
"IPHONE 15 PRO MAX AZUL TITANIO"             → Titanium Blue
"XIAOMI REDMI NOTE 12 ICE BLUE 128GB"        → Ice Blue
"MOTO G54 MIDNIGHT BLACK"                    → Midnight Black
"HONOR X7A AZUL NAUTICO"                     → Navy Blue
"NOKIA G21 BL 64GB"                          → BL (fragmento)
"HTC 4351 ATLAS"                             → NO COLOR
```

## 🛠️ Solución de Problemas

**Error: ModuleNotFoundError**
```bash
pip install -r requirements.txt
```

**Error: PermissionError al guardar**
- Cierra el archivo Excel si está abierto

**El modelo genera "NO COLOR" para todo**
- Verifica que el archivo `.gguf` esté correctamente descargado
- Prueba aumentar `max_tokens` en `generation_params`

## 📝 Licencia

MIT

## 👤 Autor

**cvazzz**
- GitHub: [@cvazzz](https://github.com/cvazzz)
