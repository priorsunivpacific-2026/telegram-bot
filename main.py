"""
Bot de Telegram con Cloud Functions 2nd Gen
Implementacion completa con multiples handlers y buenas practicas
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
    raise ValueError("TELEGRAM_TOKEN no esta configurado en las variables de entorno")


# ============================================================================
# HANDLERS DEL BOT
# ============================================================================

async def start_command(update: Update, context):
    """Handler para el comando /start"""
    user = update.effective_user
    welcome_text = (
        f"Hola {user.first_name}!\n\n"
        "Soy un bot de ejemplo corriendo en GCP Cloud Functions.\n\n"
        "Comandos disponibles:\n"
        "/start - Mensaje de bienvenida\n"
        "/help - Ver ayuda\n"
        "/info - Informacion del bot\n"
        "/button - Ver botones inline\n"
        "/echo [texto] - Repetir texto\n"
    )
    await update.message.reply_text(welcome_text)


async def help_command(update: Update, context):
    """Handler para el comando /help"""
    help_text = (
        "*Ayuda del Bot*\n\n"
        "Este bot puede hacer lo siguiente:\n"
        "- Responder a comandos\n"
        "- Procesar mensajes de texto\n"
        "- Mostrar botones interactivos\n"
        "- Y mucho mas!\n\n"
        "Envia /start para comenzar"
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def info_command(update: Update, context):
    """Handler para el comando /info"""
    info_text = (
        "*Informacion del Bot*\n\n"
        f"- Usuario: @{update.effective_user.username}\n"
        f"- ID: `{update.effective_user.id}`\n"
        f"- Chat ID: `{update.effective_chat.id}`\n"
        "- Plataforma: GCP Cloud Functions 2nd Gen\n"
        "- Framework: python-telegram-bot\n"
    )
    await update.message.reply_text(info_text, parse_mode='Markdown')


async def echo_command(update: Update, context):
    """Handler para el comando /echo - repite el texto que se le pase"""
    if context.args:
        text = ' '.join(context.args)
        await update.message.reply_text(f"Eco: {text}")
    else:
        await update.message.reply_text(
            "Uso: /echo [tu texto aqui]\n"
            "Ejemplo: /echo Hola mundo"
        )


async def button_command(update: Update, context):
    """Handler para el comando /button - muestra botones inline"""
    keyboard = [
        [
            InlineKeyboardButton("Opcion 1", callback_data='opt_1'),
            InlineKeyboardButton("Opcion 2", callback_data='opt_2'),
        ],
        [
            InlineKeyboardButton("Opcion 3", callback_data='opt_3'),
        ],
        [
            InlineKeyboardButton("Visitar Website", url='https://telegram.org'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        'Que opcion prefieres?',
        reply_markup=reply_markup
    )


async def button_callback(update: Update, context):
    """Handler para los callbacks de los botones inline"""
    query = update.callback_query
    await query.answer()

    responses = {
        'opt_1': 'Elegiste la Opcion 1',
        'opt_2': 'Elegiste la Opcion 2',
        'opt_3': 'Elegiste la Opcion 3',
    }

    response = responses.get(query.data, 'Opcion desconocida')
    await query.edit_message_text(text=response)


async def handle_message(update: Update, context):
    """Handler para mensajes de texto normales"""
    text = update.message.text.lower()
    user = update.effective_user.first_name

    # Respuestas simples basadas en palabras clave
    if 'hola' in text or 'hey' in text:
        await update.message.reply_text(f"Hola {user}! Como estas?")
    elif 'adios' in text or 'chao' in text:
        await update.message.reply_text(f"Hasta luego {user}!")
    elif 'gracias' in text:
        await update.message.reply_text("De nada!")
    elif '?' in text:
        await update.message.reply_text(
            "Interesante pregunta...\n"
            "Usa /help para ver que puedo hacer."
        )
    else:
        await update.message.reply_text(
            f"Recibi tu mensaje: '{text}'\n"
            "Usa /help para ver los comandos disponibles."
        )


async def error_handler(update: Update, context):
    """Handler para errores"""
    logger.error(f"Error: {context.error}")
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "Ocurrio un error procesando tu mensaje. "
            "Por favor intenta de nuevo."
        )


# ============================================================================
# FUNCION PRINCIPAL DE CLOUD FUNCTIONS
# ============================================================================

@functions_framework.http
def webhook(request):
    """
    Funcion principal que recibe las peticiones HTTP de Telegram.
    Esta es la funcion que Cloud Functions ejecutara cuando llegue un webhook.
    """
    try:
        # Crear la aplicacion del bot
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

        # Procesar la actualizacion recibida
        if request.method == "POST":
            # Obtener el JSON del request
            update_data = request.get_json(force=True)
            logger.info(f"Actualizacion recibida: {json.dumps(update_data, indent=2)}")

            # Crear objeto Update y procesarlo
            update = Update.de_json(update_data, application.bot)

            # Procesar la actualizacion de forma asincrona
            # IMPORTANTE: Inicializar y limpiar la aplicacion en cada request
            import asyncio

            async def process():
                await application.initialize()
                await application.process_update(update)
                await application.shutdown()

            asyncio.run(process())

            return ("OK", 200)
        else:
            return ("Method Not Allowed", 405)

    except Exception as e:
        logger.error(f"Error en webhook: {str(e)}", exc_info=True)
        return (f"Error: {str(e)}", 500)
