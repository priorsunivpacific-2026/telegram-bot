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
from translations import get_text, detect_language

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
    lang = detect_language(user.first_name or "")
    welcome_text = get_text('welcome_greeting', lang, name=user.first_name)
    intro = get_text('welcome_intro', lang)
    capabilities = get_text('welcome_capabilities', lang)
    cap_places = get_text('capability_places', lang)
    cap_events = get_text('capability_events', lang)
    cap_food = get_text('capability_food', lang)
    cap_transport = get_text('capability_transport', lang)
    cap_culture = get_text('capability_culture', lang)
    cap_directions = get_text('capability_directions', lang)
    instructions = get_text('welcome_instructions', lang)
    commands = get_text('useful_commands', lang)
    cmd_help = get_text('cmd_help_desc', lang)
    cmd_info = get_text('cmd_info_desc', lang)
    cmd_language = get_text('cmd_language_desc', lang)
    text = f"{welcome_text}\n\n{intro}\n\n{capabilities}\n{cap_places}\n{cap_events}\n{cap_food}\n{cap_transport}\n{cap_culture}\n{cap_directions}\n\n{instructions}\n\n{commands}\n{cmd_help}\n{cmd_info}\n{cmd_language}"
    await update.message.reply_text(text)


async def help_command(update: Update, context):
    """Handler para el comando /help"""
    user = update.effective_user
    lang = detect_language(user.first_name or "")
    help_title = get_text('help_title', lang)
    help_intro = get_text('help_intro', lang)
    help_places = get_text('help_places', lang)
    help_events = get_text('help_events', lang)
    help_food = get_text('help_food', lang)
    help_directions = get_text('help_directions', lang)
    help_languages = get_text('help_languages', lang)
    help_examples_title = get_text('help_examples_title', lang)
    help_example_1 = get_text('help_example_1', lang)
    help_example_2 = get_text('help_example_2', lang)
    help_example_3 = get_text('help_example_3', lang)
    help_example_4 = get_text('help_example_4', lang)
    help_commands_title = get_text('help_commands_title', lang)
    text = f"{help_title}\n{help_intro}\n{help_places}\n{help_events}\n{help_food}\n{help_directions}\n{help_languages}\n{help_examples_title}\n{help_example_1}\n{help_example_2}\n{help_example_3}\n{help_example_4}\n{help_commands_title}"
    await update.message.reply_text(text, parse_mode='Markdown')


async def info_command(update: Update, context):
    """Handler para el comando /info"""
    user = update.effective_user
    lang = detect_language(user.first_name or "")
    info_title = get_text('info_title', lang)
    info_user_id = get_text('info_user_id', lang, user_id=user.id)
    info_username = get_text('info_username', lang, username=user.username or "-")
    info_language = get_text('info_language', lang, language=lang)
    info_chat_type = get_text('info_chat_type', lang, chat_type=update.effective_chat.type)
    text = f"{info_title}\n{info_user_id}\n{info_username}\n{info_language}\n{info_chat_type}\nGCP Cloud Functions 2nd Gen\npython-telegram-bot"
    await update.message.reply_text(text, parse_mode='Markdown')


async def echo_command(update: Update, context):
    """Handler para el comando /echo - repite el texto que se le pase"""
    if context.args:
        text = ' '.join(context.args)
        await update.message.reply_text(f"🔊 Eco: {text}")
    else:
        await update.message.reply_text(
            "Uso: /echo [tu texto aquí]\n"
            "Ejemplo: /echo Hola mundo"
        )


async def button_command(update: Update, context):
    """Handler para el comando /button - muestra botones inline"""
    user = update.effective_user
    lang = detect_language(user.first_name or "")
    btn1 = get_text('btn_spanish', lang)
    btn2 = get_text('btn_english', lang)
    keyboard = [
        [
            InlineKeyboardButton(btn1, callback_data='opt_1'),
            InlineKeyboardButton(btn2, callback_data='opt_2'),
        ],
        [
            InlineKeyboardButton("🌐 Website", url='https://telegram.org'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(get_text('language_select', lang), reply_markup=reply_markup)


async def button_callback(update: Update, context):
    """Handler para los callbacks de los botones inline"""
    query = update.callback_query
    await query.answer()
    
    responses = {
        'opt_1': get_text('language_changed', 'es'),
        'opt_2': get_text('language_changed', 'en'),
    }
    response = responses.get(query.data, get_text('error_generic', 'es'))
    await query.edit_message_text(text=response)


async def handle_message(update: Update, context):
    """Handler para mensajes de texto normales"""
    text = update.message.text
    lang = detect_language(text)
    user = update.effective_user.first_name
    text_lower = text.lower()
    if 'hola' in text_lower or 'hey' in text_lower or 'hello' in text_lower:
        await update.message.reply_text(get_text('welcome_greeting', lang, name=user))
    elif 'adiós' in text_lower or 'chao' in text_lower or 'bye' in text_lower:
        await update.message.reply_text(get_text('btn_back', lang))
    elif 'gracias' in text_lower or 'thanks' in text_lower:
        await update.message.reply_text(get_text('btn_confirm', lang))
    elif '?' in text:
        await update.message.reply_text(get_text('thinking', lang))
    else:
        await update.message.reply_text(get_text('no_text', lang))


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