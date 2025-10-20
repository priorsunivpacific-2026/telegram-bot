"""
Bot de Telegram con Cloud Functions 2nd Gen
Implementación completa con múltiples handlers y buenas prácticas
"""

import os
import json
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters
)
import functions_framework

# Configurar logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Token del bot desde variable de entorno
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')

if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN no está configurado en las variables de entorno")


# ============================================================================
# HANDLERS DEL BOT
# ============================================================================

async def start_command(update: Update, context):
    """Handler para el comando /start"""
    user = update.effective_user
    welcome_text = (
        f"¡Hola {user.first_name}! =K\n\n"
        "Soy un bot de ejemplo corriendo en GCP Cloud Functions.\n\n"
        "Comandos disponibles:\n"
        "/start - Mensaje de bienvenida\n"
        "/help - Ver ayuda\n"
        "/info - Información del bot\n"
        "/button - Ver botones inline\n"
        "/echo [texto] - Repetir texto\n"
    )
    await update.message.reply_text(welcome_text)


async def help_command(update: Update, context):
    """Handler para el comando /help"""
    help_text = (
        "> *Ayuda del Bot*\n\n"
        "Este bot puede hacer lo siguiente:\n"
        "" Responder a comandos\n"
        "" Procesar mensajes de texto\n"
        "" Mostrar botones interactivos\n"
        "" Y mucho más!\n\n"
        "Envía /start para comenzar"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def info_command(update: Update, context):
    """Handler para el comando /info"""
    info_text = (
        "9 *Información del Bot*\n\n"
        f"" Usuario: @{update.effective_user.username}\n"
        f"" ID: `{update.effective_user.id}`\n"
        f"" Chat ID: `{update.effective_chat.id}`\n"
        "" Plataforma: GCP Cloud Functions 2nd Gen\n"
        "" Framework: python-telegram-bot\n"
    )
    await update.message.reply_text(info_text, parse_mode='Markdown')


async def echo_command(update: Update, context):
    """Handler para el comando /echo - repite el texto que se le pase"""
    if context.args:
        text = ' '.join(context.args)
        await update.message.reply_text(f"=
 Eco: {text}")
    else:
        await update.message.reply_text(
            "Uso: /echo [tu texto aquí]\n"
            "Ejemplo: /echo Hola mundo"
        )


async def button_command(update: Update, context):
    """Handler para el comando /button - muestra botones inline"""
    keyboard = [
        [
            InlineKeyboardButton("Opción 1", callback_data='opt_1'),
            InlineKeyboardButton("Opción 2", callback_data='opt_2'),
        ],
        [
            InlineKeyboardButton("Opción 3", callback_data='opt_3'),
        ],
        [
            InlineKeyboardButton("< Visitar Website", url='https://telegram.org'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        '¿Qué opción prefieres?',
        reply_markup=reply_markup
    )


async def button_callback(update: Update, context):
    """Handler para los callbacks de los botones inline"""
    query = update.callback_query
    await query.answer()

    responses = {
        'opt_1': ' Elegiste la Opción 1',
        'opt_2': ' Elegiste la Opción 2',
        'opt_3': ' Elegiste la Opción 3',
    }

    response = responses.get(query.data, 'L Opción desconocida')
    await query.edit_message_text(text=response)


async def handle_message(update: Update, context):
    """Handler para mensajes de texto normales"""
    text = update.message.text.lower()
    user = update.effective_user.first_name

    # Respuestas simples basadas en palabras clave
    if 'hola' in text or 'hey' in text:
        await update.message.reply_text(f"¡Hola {user}! ¿Cómo estás? =
")
    elif 'adiós' in text or 'chao' in text:
        await update.message.reply_text(f"¡Hasta luego {user}! =K")
    elif 'gracias' in text:
        await update.message.reply_text("¡De nada! =")
    elif '?' in text:
        await update.message.reply_text(
            "Interesante pregunta... >\n"
            "Usa /help para ver qué puedo hacer."
        )
    else:
        await update.message.reply_text(
            f"Recibí tu mensaje: '{text}'\n"
            "Usa /help para ver los comandos disponibles."
        )


async def error_handler(update: Update, context):
    """Handler para errores"""
    logger.error(f"Error: {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "Ocurrió un error procesando tu mensaje. "
            "Por favor intenta de nuevo."
        )


# ============================================================================
# FUNCIÓN PRINCIPAL DE CLOUD FUNCTIONS
# ============================================================================

@functions_framework.http
def webhook(request):
    """
    Función principal que recibe las peticiones HTTP de Telegram.
    Esta es la función que Cloud Functions ejecutará cuando llegue un webhook.
    """
    try:
        # Crear la aplicación del bot
        application = Application.builder().token(TELEGRAM_TOKEN).build()

        # Registrar todos los handlers
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("info", info_command))
        application.add_handler(CommandHandler("echo", echo_command))
        application.add_handler(CommandHandler("button", button_command))
        application.add_handler(CallbackQueryHandler(button_callback))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        application.add_error_handler(error_handler)

        # Procesar la actualización recibida
        if request.method == "POST":
            # Obtener el JSON del request
            update_data = request.get_json(force=True)
            logger.info(f"Actualización recibida: {json.dumps(update_data, indent=2)}")

            # Crear objeto Update y procesarlo
            update = Update.de_json(update_data, application.bot)

            # Procesar la actualización de forma asíncrona
            import asyncio
            asyncio.run(application.process_update(update))

            return {"statusCode": 200, "body": "OK"}
        else:
            return {"statusCode": 405, "body": "Method Not Allowed"}

    except Exception as e:
        logger.error(f"Error en webhook: {str(e)}", exc_info=True)
        return {"statusCode": 500, "body": f"Error: {str(e)}"}
