#!/usr/bin/env python3
"""
Script para ejecutar el bot de Telegram LOCALMENTE en modo polling
Este script NO requiere Cloud Functions ni webhooks

Uso:
    python3 run_bot_local.py

Variables de entorno requeridas:
    TELEGRAM_TOKEN - Token del bot de Telegram
    GEMINI_API_KEY - API key de Google Gemini
"""

import os
import sys
import logging
import asyncio

# Configurar logging primero
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Intentar cargar dotenv si está disponible
try:
    from dotenv import load_dotenv
    load_dotenv()
    logger.info("✅ Variables cargadas desde .env")
except ImportError:
    logger.warning("⚠️  python-dotenv no instalado, usando variables del sistema")
    logger.warning("Exporta las variables manualmente: export TELEGRAM_TOKEN=xxx")

# Importar componentes del bot
try:
    from telegram import Update
    from telegram.ext import (
        Application,
        CommandHandler,
        MessageHandler,
        CallbackQueryHandler,
        filters
    )
except ImportError:
    logger.error("Error: python-telegram-bot no está instalado")
    logger.error("Ejecuta: pip install python-telegram-bot")
    sys.exit(1)


# Verificar variables de entorno
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')

if not TELEGRAM_TOKEN:
    logger.error("❌ TELEGRAM_TOKEN no está configurado")
    logger.error("Agrega TELEGRAM_TOKEN a tu archivo .env o exporta la variable")
    sys.exit(1)

if not GEMINI_API_KEY:
    logger.warning("⚠️  GEMINI_API_KEY no está configurado")
    logger.warning("El bot funcionará con respuestas limitadas sin IA")


# ============================================================================
# HANDLERS DEL BOT CON SISTEMA MULTI-AGENTE
# ============================================================================

async def start_command(update: Update, context):
    """Handler para /start - Bienvenida personalizada"""
    user = update.effective_user

    welcome_message = f"""
¡Hola {user.first_name}! 👋

Soy **AnaMilé**, tu asistente turístico inteligente para Cali, Colombia 🇨🇴

🎯 **Puedo ayudarte con:**
• 🏛️ Lugares turísticos y atracciones
• 🎉 Eventos culturales y festivales
• 🍽️ Restaurantes y gastronomía local
• 🚌 Transporte y cómo llegar
• 📰 Noticias y actualidad de Cali
• 🛍️ Shopping y centros comerciales
• 🎫 **NUEVO: Reservas de tours** (Narcos Tour, Street Food Tour, etc.)

💬 **Solo pregúntame:**
"¿Qué lugares turísticos hay en Cali?"
"Eventos esta semana"
"Reservar Narcos Tour para 2 personas"

📱 Comandos útiles:
/help - Ver ayuda detallada
/info - Información del bot
"""

    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context):
    """Handler para /help - Ayuda detallada"""
    help_text = """
📚 **AYUDA - AnaMilé Bot**

🔍 **Cómo usar el bot:**
Simplemente escríbeme en lenguaje natural y te responderé con información turística de Cali.

🎯 **Ejemplos de consultas:**

**Lugares turísticos:**
• "Lugares para visitar en Cali"
• "Qué conocer en San Antonio"
• "Museos en Cali"

**Eventos:**
• "Eventos esta semana"
• "Festival de Salsa cuándo es"
• "Qué hacer este fin de semana"

**Gastronomía:**
• "Dónde comer en Cali"
• "Restaurantes tradicionales"
• "Comida típica valluna"

**Transporte:**
• "Cómo llegar a Tres Cruces"
• "Rutas del MIO"

**Reservas (NUEVO):**
• "Quiero reservar el Narcos Tour"
• "Reservar Street Food Tour para 3 personas mañana"

📱 **Comandos disponibles:**
/start - Mensaje de bienvenida
/help - Esta ayuda
/info - Información del bot
/stats - Estadísticas del sistema

🌐 **Multiidioma:**
Puedo responderte en español o inglés automáticamente.

¿En qué más puedo ayudarte? 😊
"""
    await update.message.reply_text(help_text)


async def info_command(update: Update, context):
    """Handler para /info - Información del sistema"""
    user = update.effective_user

    info_text = f"""
ℹ️ **INFORMACIÓN DEL BOT**

👤 **Tu información:**
• ID: `{user.id}`
• Username: @{user.username or 'sin username'}
• Nombre: {user.first_name}

🤖 **Bot:**
• Nombre: AnaMilé
• Versión: 2.0 (con Sistema de Reservas)
• Agentes: 7 especializados
• Modo: Local (Polling)

🧠 **Agentes especializados:**
1. LugaresAgent - Lugares turísticos
2. EventosAgent - Eventos y festivales
3. TransporteAgent - Rutas y transporte
4. NoticiasAgent - Noticias de Cali
5. ShoppingAgent - Compras y malls
6. **ReservationAgent** - Reservas de tours 🆕
7. SynthesizerAgent - Síntesis de respuestas

⚡ **Tecnología:**
• Google Gemini AI
• Multi-Agent System
• Context Caching
• FastAPI Backend disponible

🌐 Cloud Run URL: https://cali-tourist-agent-backend-695994022901.us-central1.run.app
"""
    await update.message.reply_text(info_text, parse_mode='Markdown')


async def stats_command(update: Update, context):
    """Handler para /stats - Estadísticas del sistema"""
    try:
        from multi_agent_system import get_multi_agent_system
        from contacts_database import get_stats

        # Stats de contactos
        contact_stats = get_stats()

        stats_text = f"""
📊 **ESTADÍSTICAS DEL SISTEMA**

🏢 **Base de datos de contactos:**
• Tour Operadores: {contact_stats['tour_operators']}
• Hoteles: {contact_stats['hotels']}
• Puntos Oficiales: {contact_stats['official_info']}
• **Total contactos:** {contact_stats['total']}

🤖 **Sistema Multi-Agente:**
• Estado: ✅ Activo
• Agentes: 7 especializados
• Modo: Parallel execution

📦 **Módulos cargados:**
✅ Multi-Agent System
✅ Gemini Client
✅ Reservation System
✅ Contact Database
✅ Email Service (opcional)

🌐 **Idiomas soportados:**
• Español 🇪🇸
• English 🇬🇧
"""
        await update.message.reply_text(stats_text)

    except Exception as e:
        await update.message.reply_text(f"Error obteniendo estadísticas: {str(e)}")


async def handle_message(update: Update, context):
    """Handler para mensajes de texto - Procesa con sistema multi-agente"""
    try:
        user_message = update.message.text
        user_id = str(update.effective_user.id)

        logger.info(f"Mensaje de {user_id}: {user_message[:100]}...")

        # Detectar idioma
        try:
            from language_detector import detect_language_auto
            language = detect_language_auto(user_message)
        except:
            language = 'es'

        # Procesar con sistema multi-agente
        try:
            from multi_agent_system import get_multi_agent_system

            mas = get_multi_agent_system()

            # Enviar "escribiendo..." mientras procesa
            await update.message.chat.send_action(action="typing")

            # Procesar query
            result = await mas.process_query(
                user_message=user_message,
                language=language,
                user_context={'user_id': user_id}
            )

            # Enviar respuesta
            response = result.final_response

            # Limitar longitud si es muy larga
            if len(response) > 4000:
                response = response[:3900] + "\n\n... (respuesta truncada por longitud)"

            await update.message.reply_text(response)

            logger.info(f"Respuesta enviada ({len(response)} chars) usando agentes: {result.agents_used}")

        except Exception as e:
            logger.error(f"Error en multi-agent system: {e}", exc_info=True)

            # Fallback a respuesta simple
            fallback_responses = {
                'es': f"Disculpa, tuve un problema procesando tu mensaje. Por favor intenta de nuevo o usa /help para ver ejemplos.",
                'en': f"Sorry, I had a problem processing your message. Please try again or use /help for examples."
            }
            await update.message.reply_text(fallback_responses.get(language, fallback_responses['es']))

    except Exception as e:
        logger.error(f"Error en handle_message: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Ocurrió un error inesperado. Por favor intenta de nuevo."
        )


async def error_handler(update: Update, context):
    """Handler global de errores"""
    logger.error(f"Error: {context.error}", exc_info=context.error)

    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Ocurrió un error procesando tu mensaje. Por favor intenta de nuevo."
        )


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal - Ejecuta el bot en modo polling (local)"""

    logger.info("="*60)
    logger.info("🤖 INICIANDO ANAMILE BOT - MODO LOCAL")
    logger.info("="*60)

    # Verificar sistema multi-agente
    try:
        from multi_agent_system import get_multi_agent_system
        mas = get_multi_agent_system()
        logger.info("✅ Sistema multi-agente inicializado")
    except Exception as e:
        logger.warning(f"⚠️  Sistema multi-agente no disponible: {e}")
        logger.warning("El bot funcionará con capacidades limitadas")

    # Crear aplicación del bot
    logger.info(f"📱 Conectando con Telegram...")
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # Registrar handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("info", info_command))
    application.add_handler(CommandHandler("stats", stats_command))

    # Handler para todos los mensajes de texto
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Handler de errores
    application.add_error_handler(error_handler)

    logger.info("✅ Handlers registrados")
    logger.info("="*60)
    logger.info("🚀 BOT INICIADO - Escuchando mensajes...")
    logger.info("="*60)
    logger.info("Presiona Ctrl+C para detener el bot")
    logger.info("")

    # Iniciar bot en modo polling
    try:
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    except KeyboardInterrupt:
        logger.info("\n👋 Bot detenido por el usuario")
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
