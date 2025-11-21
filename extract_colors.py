
    # ==========================================
# 1. CONFIGURACIÓN E IMPORTS
# ==========================================
import os
import pandas as pd
import gc
from tqdm.auto import tqdm
from llama_cpp import Llama 

# ==========================================
# 2. RUTAS Y CARGA DEL MODELO
# ==========================================
# 🚨 ASEGÚRATE DE QUE ESTAS RUTAS SON EXACTAS EN TU PC 🚨
MODELO_GGUF_PATH = r"C:\Users\User\Desktop\Color_Extractor\Qwen3-8B-Q4_K_M.gguf"
ARCHIVO_ENTRADA = r"C:\Users\User\Downloads\Model_color.xlsx"
ARCHIVO_RESPALDO = r"C:\Users\User\Downloads\Model_color_RESPALDO_AUTO.xlsx"
ARCHIVO_FINAL = r"C:\Users\User\Downloads\Model_color_FINAL.xlsx"

# Configuración de Hardware (CPU i5-13420H)
num_hilos = os.cpu_count() 
print(f"🏎️ Cargando Motor GGUF desde: {MODELO_GGUF_PATH}")

try:
    # Ajustes clave para CPU: n_gpu_layers=0 y n_threads=MAX
    llm = Llama(
        model_path=MODELO_GGUF_PATH,
        n_ctx=2048,           # Suficiente para el prompt largo
        n_threads=num_hilos, 
        n_gpu_layers=0,
        n_batch=256,          # Aumentado para mejor rendimiento      
        verbose=False        
    )
    print(f"✅ Modelo cargado correctamente usando {num_hilos} hilos.")
except Exception as e:
    print(f"❌ Error fatal cargando el modelo: {e}")
    print("⚠️ VERIFICA: ¿Instalaste 'llama-cpp-python'? ¿La ruta del modelo es correcta?")
    exit()

# ==========================================
# 3. CARGA DE DATOS
# ==========================================
col_idx = 2 

try:
    if os.path.exists(ARCHIVO_RESPALDO):
        print(f"⚠️ Se encontró respaldo. Cargando: {ARCHIVO_RESPALDO}")
        df = pd.read_excel(ARCHIVO_RESPALDO)
        if 'COLOR_IA' not in df.columns: df['COLOR_IA'] = None
    else:
        print(f"📂 Cargando archivo original: {ARCHIVO_ENTRADA}")
        df = pd.read_excel(ARCHIVO_ENTRADA)
        df['COLOR_IA'] = None 

    items = df.iloc[:, col_idx].astype(str).tolist()
    print(f"📝 Total de registros: {len(items)}")

except Exception as e:
    print(f"❌ Error cargando Excel: {e}")
    exit()

# ==========================================
# 4. DEFINICIÓN DEL PROMPT
# ==========================================
def create_prompt(product_text):
    return f"""You are an expert system specialized in extracting cellphone colors from product names.

Follow these rules STRICTLY and WITHOUT EXCEPTIONS:

===============================================================================
CRITICAL RULES
===============================================================================
1. Output ONLY the color name in ENGLISH.
2. If the color appears in Spanish, translate it to English.
3. PRESERVE all adjectives. NEVER simplify colors.
   Mandatory adjectives to preserve: Dark, Light, Deep, Ice, Sky, Navy, Midnight,
   Space, Cosmic, Pearl, Metallic, Starlight, etc.
4. Ignore EVERYTHING that is not a color:
   - Storage: 32GB, 64GB, 128GB, 256GB, 512GB
   - Networks: 5G, 4G, LTE, NFC
   - Brands: Samsung, Motorola, Xiaomi, Apple, etc.
   - Model numbers: A54, 14 Pro Max, Y29s, G5, SE, PRO, MAX, etc.
5. If NO real color exists, output EXACTLY:
   NO COLOR

===============================================================================
PRIORITY RULE
===============================================================================
If the text contains BOTH:
- any real color (full or partial, 3+ letters, English or Spanish), AND
- any 1–2 letter fragments (BL, BK, WH, NE, SE, etc.)

→ ALWAYS choose the REAL COLOR and ignore the 1–2 letter fragment.
→ NEVER combine them.

Example:
“Ice Blue BL” → Ice Blue

===============================================================================
SPANISH → ENGLISH TRANSLATION TABLE
===============================================================================
rosa/rosado → Pink
morado/púrpura → Purple
azul → Blue
verde → Green
negro → Black
blanco → White
rojo → Red
amarillo → Yellow
gris → Gray
dorado/oro → Gold
plata/plateado → Silver
vino/guinda → Burgundy
azul hielo → Ice Blue
azul cielo → Sky Blue
azul marino → Navy Blue
celeste → Sky Blue
turquesa → Turquoise
negro carbón/carbón → Carbon Black

===============================================================================
2-LETTER SEQUENCES RULE (UPDATED — NO COLOR CODES)
===============================================================================
If the text contains ANY real color (complete or partial, 3+ letters):
→ Return the real color.

If the text contains NO real color and ONLY 1–2 letter fragments:
→ DO NOT interpret them as colors.
→ DO NOT translate them.
→ Return the fragment EXACTLY as it appears (BL → BL, BK → BK, NE → NE, SE → SE).
→ iPhone models like “SE” MUST NOT be treated as colors.

Example:
“Redmi 12 SE 128GB” → SE
“Samsung A15 BL 128GB” → BL
“Nokia G21 NE 64GB” → NE

===============================================================================
ADVANCED COLOR INFERENCE (MANDATORY)
===============================================================================
You MUST detect colors even when partially written, cut, incomplete or misspelled.

Examples:
naran, naranj → Orange
azu, azl, asul → Blue
verd, ver, vrde → Green
ama, amar, amaril → Yellow
pur, purp → Purple
ros, rosa, rsd → Pink
dor, dora → Gold
pla, plat, platea → Silver
neg, ngr → Black
gri, gris → Gray
lav, lavan → Lavender
turq, turques → Turquoise
champ, champa → Champagne
carbon, carb → Carbon Black

===============================================================================
FINAL OUTPUT RULES
===============================================================================
• Output ONLY the color
• No punctuation
• No explanations
• No reasoning
• No extra words
• No quotes

Input: {product_text}
Output:"""

# ==========================================
# 5. LIMPIEZA DE SALIDA
# ==========================================
def clean_color_output(raw_output, original_input):
    if not raw_output or not raw_output.strip(): 
        return "NO COLOR"
    
    # Extraer primera línea y limpiar
    color = raw_output.split('\n')[0].strip()
    color = color.replace('"', '').replace("'", '').replace('.', '').replace(',', '').strip()
    
    # Si es muy largo o vacío después de limpiar
    if len(color) > 50 or len(color) == 0: 
        return "NO COLOR"
    
    # Capitalizar correctamente
    if color != "NO COLOR":
        words = color.split()
        capitalized = [w.capitalize() if w.lower() not in ['and','of','the'] else w.lower() for w in words]
        color = ' '.join(capitalized)
    
    return color

# ==========================================
# 6. EJECUCIÓN
# ==========================================
generation_params = {
    "max_tokens": 20,     # Más tokens para respuestas complejas
    "temperature": 0.2,   # Más variación para evitar loops
    "top_p": 0.9,
    "echo": False,
    "stop": ["\n", "Input:", "Example:"],  # Más stop tokens
}

print(f"\n🚀 INICIANDO PROCESO (Modo CPU Local)...")
processed_count = 0

# OPCIÓN 1: Limpiar toda la columna antes de empezar (RECOMENDADO)
df['COLOR_IA'] = None

for i in tqdm(range(len(df)), desc="Procesando filas"):
    # OPCIÓN 2: Solo saltar si ya tiene un color válido (no errores)
    if pd.notna(df.at[i, 'COLOR_IA']) and not str(df.at[i, 'COLOR_IA']).startswith('ERROR'):
        continue

    item_text = str(items[i])
    prompt_text = create_prompt(item_text)

    try:
        # INFERENCIA LOCAL
        output = llm.create_completion(prompt=prompt_text, **generation_params)
        raw_output = output['choices'][0]['text']
        clean_color = clean_color_output(raw_output, item_text)
        df.at[i, 'COLOR_IA'] = clean_color
        
        # Mostrar progreso cada 10 filas
        if (i + 1) % 1 == 0:
            print(f"\n[Fila {i+1}] '{item_text[:50]}...' -> {clean_color}")
        
    except Exception as e:
        error_msg = f"ERROR: {str(e)}"
        df.at[i, 'COLOR_IA'] = error_msg
        print(f"\n❌ [Fila {i+1}] '{item_text[:50]}...' -> {error_msg}")
    
    processed_count += 1
    if processed_count % 20 == 0:  # Optimizado: guardar menos seguido
        try:
            df.to_excel(ARCHIVO_RESPALDO, index=False)
            gc.collect()
        except PermissionError:
            print(f"\n⚠️ No se pudo guardar respaldo (archivo abierto). Continuando...")
        except Exception as e:
            print(f"\n⚠️ Error guardando respaldo: {e}. Continuando...")

print(f"\n💾 Guardando archivo final en: {ARCHIVO_FINAL}")
try:
    df.to_excel(ARCHIVO_FINAL, index=False)
    print("✅ Archivo guardado exitosamente")
except PermissionError:
    print("❌ ERROR: Archivo abierto. Ciérralo y vuelve a ejecutar para guardar.")
except Exception as e:
    print(f"❌ ERROR guardando: {e}")