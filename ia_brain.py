import os
import json
from google import genai
from dotenv import load_dotenv
from datetime import datetime
from datetime import datetime, timedelta, timezone

# Cargar variables de entorno
load_dotenv()

# Inicializar el cliente con la nueva librería oficial
# Por defecto buscará automáticamente la variable GEMINI_API_KEY en tu archivo .env
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def procesar_mensaje(texto_usuario):
    """
    Toma el texto del usuario, lo envía a Gemini con un prompt estricto
    y devuelve un diccionario de Python (parseado desde JSON).
    """
    
    # Configurar explícitamente la zona horaria a UTC-6 (Centro de México)
    tz_mexico = timezone(timedelta(hours=-6))
    fecha_actual = datetime.now(tz_mexico).strftime("%Y-%m-%d")
    
    system_prompt = f"""
    Eres un asistente personal de análisis de datos y bitácora. 
    Hoy es {fecha_actual}. 
    
    Tu tarea es leer el texto del usuario y extraer la información estrictamente en el siguiente formato JSON. No respondas con nada más que el JSON válido.
    
    Reglas de extracción:
    1. "fecha": Si el usuario dice "ayer", calcula la fecha anterior a hoy. Si no especifica, usa la fecha de hoy. Formato YYYY-MM-DD.
    2. "diario_texto": Toma el mensaje original, corrige la ortografía y redactalo en primera persona como una entrada de diario reflexiva y profesional.
    3. "score_salud": Calcula un valor del 0 al 100. Inicia en 50. Suma puntos por cosas positivas (ej. hacer ejercicio, estudiar, tocar guitarra, dormir bien, avanzar en el trabajo). Resta por excesos (ej. mucho tiempo en videojuegos, alcohol, mala comida).
    4. "tags": Crea una lista de palabras clave basadas en las actividades (ej. ["Guitarra", "Lectura", "Trabajo", "Transporte", "Videojuegos"]).
    5. "gastos": Extrae cualquier gasto mencionado. Si no hay gastos, devuelve una lista vacía []. Cada gasto debe tener "concepto", "monto" (solo el número) y "categoria" (ej. Comida, Transporte, Ocio, Fijo, Familia).

    Estructura JSON esperada:
    {{
        "fecha": "YYYY-MM-DD",
        "diario_texto": "Hoy fue un día productivo...",
        "score_salud": 85,
        "tags": ["Tag1", "Tag2"],
        "gastos": [
            {{"concepto": "Pasaje", "monto": 50, "categoria": "Transporte"}}
        ]
    }}
    """

    try:
        # Nueva forma de llamar al modelo en la API actual
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"{system_prompt}\n\nMensaje del usuario: {texto_usuario}"
        )
        
        # Limpiar la respuesta por si la IA le agrega formato Markdown
        texto_limpio = response.text.replace("```json", "").replace("```", "").strip()
        
        # Convertir la respuesta de texto limpio a un diccionario de Python
        datos = json.loads(texto_limpio)
        return datos

    except Exception as e:
        print(f"Error procesando con Gemini: {e}")
        if 'response' in locals():
            print(f"Texto crudo de la IA: {response.text}")
        return None

# --- Bloque de prueba ---
if __name__ == "__main__":
    mensaje_prueba = "Hoy estudié inglés 20min, practiqué guitarra, jugué un rato Spider-Man 2 para relajarme y comí una pechuga empanizada. Gasté 50 pesos en los pasajes y le transferí 800 a mi mamá."
    resultado = procesar_mensaje(mensaje_prueba)
    
    print("--- RESULTADO DE LA IA ---")
    print(json.dumps(resultado, indent=2, ensure_ascii=False))