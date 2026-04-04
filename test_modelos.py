import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

print("Modelos disponibles para tu API Key:")
for modelo in client.models.list():
    # Filtramos para que solo muestre los de la familia Gemini 1.5
    #if "1.5" in modelo.name:
    #    print(modelo.name)
    print(modelo.name)