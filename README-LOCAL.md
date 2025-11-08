# 🤖 Ejecutar AnaMilé Bot LOCALMENTE

Guía paso a paso para ejecutar el bot de Telegram en tu máquina local (sin Cloud Run ni webhooks).

---

## 📋 Requisitos Previos

1. **Python 3.11+** instalado
2. **Git** instalado
3. **Token de Telegram Bot** (ya tienes: `8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI`)
4. **Gemini API Key** (ya tienes configurada)

---

## 🚀 Instalación y Configuración

### Paso 1: Clonar el Repositorio (si no lo tienes)

```bash
git clone https://github.com/Joseph9202/TELEGRAM-BOT.git
cd TELEGRAM-BOT
```

### Paso 2: Crear Entorno Virtual

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate  # En Linux/Mac
# o
venv\Scripts\activate  # En Windows
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Esto instalará:**
- `python-telegram-bot==21.9` - Librería de Telegram
- `google-generativeai==0.3.2` - Gemini AI
- `fastapi`, `uvicorn`, `gunicorn` - Backend API
- `beautifulsoup4`, `lxml` - Web scraping
- `pydantic`, `python-dotenv` - Utilidades
- Y todas las demás dependencias

### Paso 4: Configurar Variables de Entorno

Ya tienes el archivo `.env` creado con las credenciales correctas:

```bash
# Verifica que .env existe
cat .env
```

Debería contener:
```
TELEGRAM_TOKEN=8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI
GEMINI_API_KEY=AIzaSyAVkKzumoJKwsxzcyj9jwjbgvfR9bmetBI
BOT_NAME=AnaMilé
DEFAULT_LANGUAGE=es
GNEWS_API_KEY=a54bba3870ae7f0c4b82f8b90621f6e2
```

---

## ▶️ Ejecutar el Bot Localmente

### Opción 1: Usando run_bot_local.py (Recomendado)

```bash
# Asegúrate de estar en el directorio del proyecto
cd /home/jose-luis-orozco/Escritorio/PacificLabs/telegram-bot

# Activar entorno virtual
source venv/bin/activate

# Ejecutar bot
python3 run_bot_local.py
```

**Salida esperada:**
```
============================================================
🤖 INICIANDO ANAMILE BOT - MODO LOCAL
============================================================
✅ Variables cargadas desde .env
📱 Conectando con Telegram...
✅ Sistema multi-agente inicializado
✅ Handlers registrados
============================================================
🚀 BOT INICIADO - Escuchando mensajes...
============================================================
Presiona Ctrl+C para detener el bot
```

### Opción 2: Sin Entorno Virtual (usando pip del sistema)

```bash
# Instalar dependencias globalmente
pip3 install python-telegram-bot google-generativeai python-dotenv

# Ejecutar
python3 run_bot_local.py
```

---

## 🧪 Probar el Bot

Una vez que el bot esté ejecutándose:

1. Abre Telegram
2. Busca tu bot: `@CaliTurismoAgentbot`
3. Envía `/start`
4. Prueba consultas:
   - "Lugares turísticos en Cali"
   - "Eventos esta semana"
   - "Quiero reservar el Narcos Tour para 2 personas"

**En la consola verás:**
```
2025-11-05 22:30:15 - __main__ - INFO - Mensaje de 123456789: Lugares turísticos en Cali...
2025-11-05 22:30:16 - multi_agent_system - INFO - Intent detectado: lugares_turisticos
2025-11-05 22:30:23 - __main__ - INFO - Respuesta enviada (1250 chars) usando agentes: ['LugaresAgent']
```

---

## 🔧 Troubleshooting

### Problema: `ModuleNotFoundError: No module named 'telegram'`

**Solución:**
```bash
pip install python-telegram-bot==21.9
```

### Problema: `TELEGRAM_TOKEN no está configurado`

**Solución:**
```bash
# Verifica que .env existe
ls -la .env

# O exporta manualmente
export TELEGRAM_TOKEN="8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI"
export GEMINI_API_KEY="AIzaSyAVkKzumoJKwsxzcyj9jwjbgvfR9bmetBI"
```

### Problema: Bot no responde

**Verificar:**
1. ¿El bot está ejecutándose? (deberías ver logs en consola)
2. ¿El webhook de Cloud Run está activo? (podría interferir)

**Solución:** Desactiva el webhook temporalmente:
```bash
# Desactivar webhook
curl -X POST https://api.telegram.org/bot8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI/deleteWebhook

# Verificar
curl https://api.telegram.org/bot8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI/getWebhookInfo
```

**Respuesta esperada:**
```json
{"ok":true,"result":{"url":"","has_custom_certificate":false,"pending_update_count":0}}
```

### Problema: Errores de Gemini API

**Solución:**
```bash
# Verifica que la API key funciona
curl https://generativelanguage.googleapis.com/v1beta/models?key=AIzaSyAVkKzumoJKwsxzcyj9jwjbgvfR9bmetBI
```

---

## 🛑 Detener el Bot

Presiona `Ctrl+C` en la terminal donde está corriendo.

```
^C
2025-11-05 22:45:30 - __main__ - INFO -
👋 Bot detenido por el usuario
```

---

## 📊 Características Disponibles en Modo Local

✅ **7 Agentes Especializados:**
1. LugaresAgent - Lugares turísticos
2. EventosAgent - Eventos y festivales
3. TransporteAgent - Rutas y transporte
4. NoticiasAgent - Noticias
5. ShoppingAgent - Compras
6. **ReservationAgent** - Reservas de tours
7. SynthesizerAgent - Síntesis

✅ **Funcionalidades:**
- Consultas en lenguaje natural
- Detección automática de idioma (ES/EN)
- Sistema multi-agente con IA
- Reservas de tours con contacto automático
- Memoria conversacional básica
- Comandos útiles (/start, /help, /info, /stats)

✅ **APIs Integradas:**
- Google Gemini AI
- GNews API (noticias)
- Web scraping en tiempo real
- Base de datos de contactos

---

## 🔄 Cambiar entre Modo Local y Cloud Run

### Local → Cloud Run

1. Detén el bot local (`Ctrl+C`)
2. Configura el webhook:
```bash
curl -X POST https://api.telegram.org/bot8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI/setWebhook \
  -d url=https://cali-tourist-agent-backend-695994022901.us-central1.run.app/webhook
```

### Cloud Run → Local

1. Elimina el webhook:
```bash
curl -X POST https://api.telegram.org/bot8167577730:AAHqptR7c2HmlLpdAYEwMTbnp4lplXDYVHI/deleteWebhook
```
2. Ejecuta el bot local:
```bash
python3 run_bot_local.py
```

---

## 💡 Consejos

1. **Desarrollo Local:** Usa modo local para pruebas rápidas y debugging
2. **Producción:** Usa Cloud Run para escalabilidad y disponibilidad 24/7
3. **Logs:** En modo local ves todos los logs en tiempo real en la consola
4. **Costos:** Modo local es gratis (solo tu electricidad 😄)

---

## 📚 Comandos Útiles

```bash
# Ver procesos de Python
ps aux | grep python

# Matar proceso del bot si se quedó colgado
pkill -f run_bot_local.py

# Ver logs en tiempo real (si rediriges a archivo)
tail -f bot.log

# Verificar estado del webhook
curl https://api.telegram.org/bot<TOKEN>/getWebhookInfo

# Test simple del bot
echo "Test" | python3 -c "from multi_agent_system import get_multi_agent_system; import asyncio; mas = get_multi_agent_system(); result = asyncio.run(mas.process_query('hola', 'es')); print(result.final_response)"
```

---

## ✅ Checklist de Verificación

Antes de ejecutar, verifica:

- [ ] Python 3.11+ instalado (`python3 --version`)
- [ ] Dependencias instaladas (`pip list | grep telegram`)
- [ ] Archivo `.env` existe y tiene las variables
- [ ] Webhook desactivado (para modo local)
- [ ] Bot no está corriendo en otro proceso

---

## 📞 Soporte

Si tienes problemas:

1. Revisa los logs en la consola
2. Verifica que todas las dependencias estén instaladas
3. Asegúrate de que el token sea válido
4. Verifica que no haya firewall bloqueando

**Bot funcionando correctamente si ves:**
```
🚀 BOT INICIADO - Escuchando mensajes...
```

---

**Desarrollado por:** AnaMilé Team
**Última actualización:** 2025-11-05
