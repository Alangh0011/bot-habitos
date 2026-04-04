import os
import requests
from dotenv import load_dotenv

# Cargar variables
load_dotenv()
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DB_BITACORA = os.getenv("NOTION_BITACORA_DB_ID")
DB_FINANZAS = os.getenv("NOTION_FINANZAS_DB_ID")

headers = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}

def buscar_bitacora(fecha):
    """Busca si ya existe una página creada para la fecha indicada."""
    url = f"https://api.notion.com/v1/databases/{DB_BITACORA}/query"
    payload = {
        "filter": {
            "property": "Fecha",
            "date": {"equals": fecha}
        }
    }
    respuesta = requests.post(url, json=payload, headers=headers)
    datos = respuesta.json()
    if datos.get("results"):
        return datos["results"][0]["id"] # Devuelve el ID de la página encontrada
    return None

def crear_bitacora(fecha, score, tags, texto):
    """Crea una página nueva en la Bitácora y le inserta el texto adentro."""
    url = "https://api.notion.com/v1/pages"
    
    # Formatear la lista de tags para Notion
    tags_formateados = [{"name": tag} for tag in tags]

    payload = {
        "parent": {"database_id": DB_BITACORA},
        "properties": {
            "Dia": {"title": [{"text": {"content": f"Registro - {fecha}"}}]}, # <-- Sin acento
            "Fecha": {"date": {"start": fecha}},
            "Score_Salud": {"number": score},
            "Tags": {"multi_select": tags_formateados},
            "Diario": {"rich_text": [{"text": {"content": texto}}]} # <--- Agrega esta línea
        },
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {"rich_text": [{"text": {"content": texto}}]}
            }
        ]
    }
    respuesta = requests.post(url, json=payload, headers=headers)
    if respuesta.status_code == 200:
        return respuesta.json()["id"]
    else:
        print("Error al crear bitácora:", respuesta.text)
        return None

def actualizar_bitacora(page_id, texto):
    """Añade un nuevo párrafo al final de una página existente."""
    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    payload = {
        "children": [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"text": {"content": f"\n[Actualización]: {texto}"}}]
                }
            }
        ]
    }
    requests.patch(url, json=payload, headers=headers)

def registrar_gastos(gastos, bitacora_id):
    """Crea registros en la tabla Finanzas y los vincula a la Bitácora."""
    url = "https://api.notion.com/v1/pages"
    
    for gasto in gastos:
        payload = {
            "parent": {"database_id": DB_FINANZAS},
            "properties": {
                "Concepto": {"title": [{"text": {"content": gasto["concepto"]}}]},
                "Monto": {"number": gasto["monto"]},
                "Categoria": {"select": {"name": gasto["categoria"]}}, # <-- Sin acento
                "Dia": {"relation": [{"id": bitacora_id}]} # <-- Sin acento
            }
        }
        respuesta = requests.post(url, json=payload, headers=headers)
        if respuesta.status_code != 200:
            print(f"Error registrando gasto {gasto['concepto']}:", respuesta.text)

def procesar_y_guardar(datos_ia):
    """Orquesta todo el flujo de guardado."""
    print(f"Verificando si ya existe registro para {datos_ia['fecha']}...")
    id_bitacora = buscar_bitacora(datos_ia["fecha"])

    if id_bitacora:
        print("¡Registro encontrado! Actualizando texto...")
        actualizar_bitacora(id_bitacora, datos_ia["diario_texto"])
    else:
        print("Creando nuevo registro del día...")
        id_bitacora = crear_bitacora(
            datos_ia["fecha"], 
            datos_ia["score_salud"], 
            datos_ia["tags"], 
            datos_ia["diario_texto"]
        )

    if id_bitacora and datos_ia.get("gastos"):
        print("Insertando gastos en la base de datos...")
        registrar_gastos(datos_ia["gastos"], id_bitacora)
        
    print("¡Operación en Notion completada con éxito!")