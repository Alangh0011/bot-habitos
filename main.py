import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Importar las funciones de nuestros otros archivos
import ia_brain
import notion_api

# Cargar variables de entorno
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde al comando /start"""
    await update.message.reply_text(
        "¡Hola! Soy tu asistente personal de bitácora. 🤖\n"
        "Estoy listo para registrar tus hábitos y gastos. ¡Cuéntame cómo estuvo tu día!"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Atrapa los mensajes de texto, los procesa con IA y los envía a Notion."""
    texto_usuario = update.message.text
    
    # 1. Avisar al usuario que estamos trabajando en ello
    mensaje_espera = await update.message.reply_text("🤔 Procesando tu mensaje...")

    try:
        # 2. Enviar el texto a Gemini para extraer el JSON
        print("Enviando a Gemini...")
        datos_extraidos = ia_brain.procesar_mensaje(texto_usuario)

        if not datos_extraidos:
            await mensaje_espera.edit_text("❌ Hubo un error al procesar el mensaje con la IA. Intenta ser más descriptivo.")
            return

        # 3. Enviar el JSON a Notion
        print("Guardando en Notion...")
        notion_api.procesar_y_guardar(datos_extraidos)

        # 4. Construir el mensaje de confirmación
        resumen = f"✅ ¡Registro guardado con éxito!\n\n"
        resumen += f"📅 Fecha: {datos_extraidos.get('fecha')}\n"
        resumen += f"❤️ Score de Salud: {datos_extraidos.get('score_salud')}%\n"
        
        gastos = datos_extraidos.get('gastos', [])
        if gastos:
            total_gastos = sum(gasto.get('monto', 0) for gasto in gastos)
            resumen += f"💸 Gastos registrados: ${total_gastos} MXN\n"
            
        resumen += f"🏷️ Etiquetas: {', '.join(datos_extraidos.get('tags', []))}"

        await mensaje_espera.edit_text(resumen)

    except Exception as e:
        print(f"Error en el flujo principal: {e}")
        await mensaje_espera.edit_text("❌ Ups, algo falló al intentar guardar en Notion. Revisa la consola del servidor.")

def main():
    """Inicia el bot"""
    print("Iniciando el bot de Telegram...")
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    # Manejadores de comandos y mensajes
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Mantener el bot escuchando
    print("Bot en línea. Presiona Ctrl+C para detener.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()