# 🧠 Bot Asistente de Bitácora Personal (IA + Telegram + Notion)

Este proyecto es un bot personal de Telegram que actúa como un asistente inteligente. Permite registrar hábitos diarios, calcular un score de salud, redactar entradas de diario y gestionar gastos financieros utilizando lenguaje natural. 

El bot procesa los mensajes de texto a través de la IA de Google (Gemini 2.5 Flash) para estructurar la información en formato JSON, y luego realiza una inserción (Upsert) en bases de datos relacionales dentro de Notion.

## 🚀 Arquitectura del Proyecto

El proyecto está dividido en tres módulos principales para mantener un código limpio y escalable:

* `main.py`: Orquestador principal. Conecta con la API de Telegram, escucha los mensajes del usuario y coordina las llamadas a la IA y a Notion.
* `ia_brain.py`: El "cerebro". Se conecta a Google AI Studio. Contiene el *System Prompt* estricto para extraer datos no estructurados y devolver un JSON tipado.
* `notion_api.py`: Capa de datos. Maneja la lógica de buscar, crear y actualizar registros en Notion, además de vincular (mediante llaves foráneas) los gastos de la tabla "Finanzas" a la "Bitácora" del día.

## 📋 Requisitos Previos

* Python 3.8 o superior.
* Cuentas activas en: Telegram, Notion y Google (para AI Studio).

---

## 🛠️ Guía de Configuración Paso a Paso

### Paso 1: Configurar Notion (Base de Datos)
1.  **Crear Tablas:** Crea dos tablas en Notion.
    * **Bitácora:** Columnas requeridas: `Dia` (Title), `Fecha` (Date), `Score_Salud` (Number), `Tags` (Multi-select), `Diario` (Text/Rich Text).
    * **Finanzas:** Columnas requeridas: `Concepto` (Title), `Monto` (Number), `Categoria` (Select), `Dia` (Relation -> Apuntando a la Bitácora).
    * *Nota Crítica:* Los nombres de las columnas deben ser **exactos y sin acentos** para evitar errores `400 Bad Request` en la API.
2.  **Crear Integración:** Ve a [notion.so/my-integrations](https://www.notion.so/my-integrations), crea una nueva integración y copia el **Internal Integration Secret**.
3.  **Dar Permisos:** En tus tablas de Notion, ve a los tres puntos (arriba a la derecha) -> *Conectar a* -> Añade tu nueva integración.
4.  **Obtener IDs:** Copia el enlace de cada tabla de Notion. El ID es la cadena de 32 caracteres que está antes del `?v=`.

### Paso 2: Configurar Telegram (Interfaz de Usuario)
1.  Abre Telegram y busca a **@BotFather**.
2.  Envía el comando `/newbot` y sigue las instrucciones para darle nombre y usuario a tu bot.
3.  Copia el **HTTP API Token** que te proporciona BotFather.

### Paso 3: Configurar Google Gemini (Motor de IA)
1.  Ve a [Google AI Studio](https://aistudio.google.com/) (preferiblemente con una cuenta personal `@gmail.com` para evitar bloqueos organizacionales).
2.  Genera una nueva **API Key** creando un proyecto nuevo.
3.  El proyecto utiliza la librería oficial `google-genai` y el modelo `gemini-2.5-flash`.

---

## 💻 Instalación y Ejecución en Local

### 1. Clonar o preparar el repositorio
Asegúrate de tener la siguiente estructura de archivos:
```text
/
├── .env
├── .gitignore
├── requirements.txt
├── main.py
├── ia_brain.py
└── notion_api.py
```

### 2. Configurar Variables de Entorno
Crea un archivo .env en la raíz del proyecto y reemplaza los valores con tus llaves e IDs:
```bash
TELEGRAM_TOKEN=tu_token_de_botfather
GEMINI_API_KEY=tu_api_key_de_google
NOTION_TOKEN=secret_tu_token_de_notion
NOTION_BITACORA_DB_ID=id_de_tu_tabla_bitacora
NOTION_FINANZAS_DB_ID=id_de_tu_tabla_finanzas
```
### 3. Crear Entorno Virtual e Instalar Dependencias
Abre tu terminal en la carpeta del proyecto y ejecuta:
```bash
# Crear entorno virtual (Windows)
python -m venv venv
.\venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

```
### 4. Ejecutar el Bot
Con el entorno virtual activado, levanta el servidor local:
```bash
python main.py

```
Si la consola muestra "Bot en línea. Presiona Ctrl+C para detener.", el sistema está listo.

--- 
## Uso del Bot
1. Abre el chat con tu bot en Telegram.
2. Envía el comando /start.
3. Escribe sobre tu día en lenguaje natural. Ejemplo:
    * "Hoy me levanté a las 8, desayuné huevos, estudié 2 horas de programación y luego fui al centro. Gasté $150 en pasajes y $200 en una comida."
4. El bot responderá indicando que está procesando, extraerá las etiquetas, generará el resumen, calculará tu score de salud y registrará todo en tus tablas de Notion automáticamente. Las actualizaciones subsecuentes en el mismo día se concatenarán en la página de Notion correspondiente.
