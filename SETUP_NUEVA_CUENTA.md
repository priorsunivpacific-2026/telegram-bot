# Guía: Configurar Bot en Nueva Cuenta

Esta guía te ayuda a desplegar el bot en una cuenta de GCP completamente nueva para testing.

---

## 📋 Checklist Pre-Deployment

Antes de empezar, asegúrate de tener:
- [ ] Acceso a Telegram (cuenta personal)
- [ ] Cuenta de Google Cloud Platform (nueva o existente)
- [ ] Tarjeta de crédito/débito (para verificar GCP, no te cobran si no pasas el free tier)

---

## Paso 1: Crear Nuevo Bot de Telegram

### 1.1 Abrir BotFather

1. Abre Telegram (web, móvil o desktop)
2. Busca: **@BotFather** (usuario oficial de Telegram)
3. Inicia conversación: `/start`

### 1.2 Crear Bot

```
1. Envía: /newbot

2. BotFather pregunta: "Alright, a new bot. How are we going to call it?"
   Responde: CaliTurismoBot  (o el nombre que prefieras)

3. BotFather pregunta: "Good. Now let's choose a username for your bot."
   Responde: cali_turismo_test_bot  (debe terminar en 'bot')

4. BotFather te dará un TOKEN:

   Done! Congratulations on your new bot...

   Use this token to access the HTTP API:
   1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789

   ⚠️ COPIA ESTE TOKEN - Lo necesitarás después
```

### 1.3 Configurar Bot (Opcional pero Recomendado)

```
# Agregar descripción
/setdescription
[Selecciona tu bot]
Escribe: Agente turístico inteligente de Cali powered by Gemini AI

# Agregar comando /start
/setcommands
[Selecciona tu bot]
Escribe:
start - Iniciar conversación
help - Ver ayuda
info - Información del bot
```

### 1.4 Guardar Token

Crea un archivo temporal en tu computadora con el token:
```
TELEGRAM_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789
```

---

## Paso 2: Configurar Google Cloud Platform

### 2.1 Crear Cuenta GCP (si no tienes)

1. Ve a: https://console.cloud.google.com
2. Inicia sesión con tu cuenta de Google
3. Si es tu primera vez:
   - Acepta los términos
   - Selecciona país
   - Activa el free trial ($300 USD gratis por 90 días)
   - Agrega método de pago (no te cobran si no pasas el free tier)

### 2.2 Crear Nuevo Proyecto

```
1. En la consola de GCP, arriba a la izquierda:
   Click en el selector de proyecto

2. Click en "NEW PROJECT"

3. Configurar:
   - Project name: cali-turismo-bot
   - Project ID: cali-turismo-bot-[random] (auto-generado)
   - Location: No organization

4. Click "CREATE"

5. Espera 30 segundos

6. Selecciona el proyecto recién creado
```

### 2.3 Habilitar APIs Necesarias

Abre Cloud Shell (icono >_ arriba a la derecha) y ejecuta:

```bash
# Configurar proyecto actual
gcloud config set project cali-turismo-bot-[tu-id]

# Habilitar APIs
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
```

Espera 1-2 minutos que se habiliten.

---

## Paso 3: Obtener Gemini API Key

### 3.1 Ir a Google AI Studio

1. Ve a: https://aistudio.google.com/app/apikey
2. Inicia sesión con la **misma cuenta de Google** de GCP
3. Si es tu primera vez, acepta los términos

### 3.2 Crear API Key

```
1. Click en "Create API key"

2. Selecciona el proyecto: cali-turismo-bot-[tu-id]

3. Click "Create API key in existing project"

4. Se genera una key como:
   AIzaSyD1234567890aBcDeFgHiJkLmNoPqRsTuV

5. ⚠️ COPIA ESTA KEY INMEDIATAMENTE
   (Solo se muestra una vez!)

6. Guárdala en tu archivo temporal:
   GEMINI_API_KEY=AIzaSyD1234567890aBcDeFgHiJkLmNoPqRsTuV
```

---

## Paso 4: Actualizar Configuración Local

### 4.1 Actualizar .env.yaml

En tu proyecto local, edita `.env.yaml`:

```bash
# Abrir editor
nano .env.yaml

# O con VS Code
code .env.yaml
```

Reemplaza con tus nuevos valores:

```yaml
# Telegram Bot Token (del Paso 1)
TELEGRAM_TOKEN: "1234567890:ABCdefGHIjklMNOpqrsTUVwxyz123456789"

# Google Gemini API Key (del Paso 3)
GEMINI_API_KEY: "AIzaSyD1234567890aBcDeFgHiJkLmNoPqRsTuV"

# Configuraciones del Bot
BOT_NAME: "CaliTurismoBot"
DEFAULT_LANGUAGE: "es"

# Configuraciones de Gemini
GEMINI_MODEL: "gemini-1.5-flash"
GEMINI_TEMPERATURE: "0.7"
GEMINI_MAX_TOKENS: "2048"
```

Guarda el archivo (Ctrl+O, Enter, Ctrl+X en nano)

### 4.2 Verificar Configuración

```bash
# Ejecutar script de verificación
./pre-deploy-check.sh
```

Deberías ver todos los checks en verde ✅

---

## Paso 5: Desplegar a Google Cloud Functions

### 5.1 Autenticar gcloud (si no lo has hecho)

```bash
# Autenticar con tu cuenta de Google
gcloud auth login

# Seguir el link que te da
# Autorizar acceso
# Copiar el código de verificación
# Pegarlo en la terminal
```

### 5.2 Configurar Proyecto

```bash
# Ver proyectos disponibles
gcloud projects list

# Configurar el proyecto
gcloud config set project cali-turismo-bot-[tu-id]

# Verificar
gcloud config get-value project
```

### 5.3 Desplegar con Script

```bash
# Opción 1: Script automático
./deploy.sh
```

**O manualmente:**

```bash
# Opción 2: Comando manual
gcloud functions deploy telegram-bot-webhook \
    --gen2 \
    --runtime=python312 \
    --region=us-central1 \
    --source=. \
    --entry-point=webhook \
    --trigger-http \
    --allow-unauthenticated \
    --env-vars-file=.env.yaml \
    --memory=256MB \
    --timeout=60s \
    --max-instances=10
```

Esto tomará **3-5 minutos**. Verás:
```
Deploying function (may take a while - up to 2 minutes)...
✓ Deploying function...done.
```

### 5.4 Obtener URL del Webhook

```bash
gcloud functions describe telegram-bot-webhook \
    --gen2 \
    --region=us-central1 \
    --format="value(serviceConfig.uri)"
```

Te dará algo como:
```
https://telegram-bot-webhook-abc123-uc.a.run.app
```

**Copia esta URL** - la necesitas para el siguiente paso.

---

## Paso 6: Configurar Webhook de Telegram

### 6.1 Método 1: Usando curl (Terminal)

```bash
# Reemplaza los valores:
# - YOUR_BOT_TOKEN: Token del Paso 1
# - YOUR_FUNCTION_URL: URL del Paso 5.4

curl "https://api.telegram.org/botYOUR_BOT_TOKEN/setWebhook?url=YOUR_FUNCTION_URL"
```

Ejemplo real:
```bash
curl "https://api.telegram.org/bot1234567890:ABCdef/setWebhook?url=https://telegram-bot-webhook-abc123-uc.a.run.app"
```

Deberías ver:
```json
{"ok":true,"result":true,"description":"Webhook was set"}
```

### 6.2 Método 2: Usando navegador

Abre en tu navegador:
```
https://api.telegram.org/botYOUR_BOT_TOKEN/setWebhook?url=YOUR_FUNCTION_URL
```

Deberías ver la misma respuesta JSON.

### 6.3 Verificar Webhook

```bash
curl "https://api.telegram.org/botYOUR_BOT_TOKEN/getWebhookInfo"
```

Deberías ver:
```json
{
  "ok": true,
  "result": {
    "url": "https://telegram-bot-webhook-abc123-uc.a.run.app",
    "has_custom_certificate": false,
    "pending_update_count": 0
  }
}
```

---

## Paso 7: Probar el Bot

### 7.1 Encontrar tu Bot

1. Abre Telegram
2. Busca: `@cali_turismo_test_bot` (o el username que elegiste)
3. Click en el bot
4. Click "START" o envía `/start`

### 7.2 Probar Funcionalidades Básicas

```
Prueba estos comandos:

1. /start
   → Deberías recibir mensaje de bienvenida

2. /help
   → Lista de comandos disponibles

3. /info
   → Información sobre ti y el bot

4. /button
   → Botones interactivos

5. /echo Hola Cali
   → El bot repite "Eco: Hola Cali"

6. Mensaje normal: "Hola"
   → El bot responde con saludo
```

### 7.3 Probar con Gemini (si configuraste la API key)

```
Envía cualquier mensaje normal (no comando):
"¿Qué lugares turísticos me recomiendas en Cali?"

Si Gemini está configurado, responderá de forma inteligente.
Si no, te dará una respuesta genérica.
```

---

## Paso 8: Ver Logs

### 8.1 Logs en Tiempo Real

```bash
# Ver últimos logs
gcloud functions logs read telegram-bot-webhook \
    --gen2 \
    --region=us-central1 \
    --limit=50

# Seguir logs en tiempo real
gcloud functions logs read telegram-bot-webhook \
    --gen2 \
    --region=us-central1 \
    --limit=50 \
    --follow
```

### 8.2 Logs en la Consola Web

1. Ve a: https://console.cloud.google.com/functions
2. Selecciona tu proyecto
3. Click en `telegram-bot-webhook`
4. Tab "LOGS"

---

## 🎉 ¡Éxito!

Si llegaste aquí, tu bot está funcionando en una cuenta nueva.

## Verificación Final

- [ ] Bot responde a `/start`
- [ ] Bot responde a `/help`
- [ ] Botones funcionan (`/button`)
- [ ] Echo funciona (`/echo test`)
- [ ] Webhook configurado correctamente
- [ ] Logs muestran requests entrantes

---

## 🚨 Troubleshooting

### Bot no responde

```bash
# 1. Verificar webhook
curl "https://api.telegram.org/botYOUR_TOKEN/getWebhookInfo"

# 2. Ver logs
gcloud functions logs read telegram-bot-webhook --gen2 --region us-central1 --limit 20

# 3. Verificar que la función está activa
gcloud functions describe telegram-bot-webhook --gen2 --region us-central1
```

### Error: "GEMINI_API_KEY not configured"

Tu API key de Gemini no está configurada o es inválida:
```bash
# Verificar .env.yaml
cat .env.yaml | grep GEMINI

# Debe mostrar tu key real, no "YOUR_GEMINI_API_KEY"
```

### Error: Permission denied

```bash
# Re-autenticar
gcloud auth login

# Verificar proyecto
gcloud config get-value project
```

---

## 📊 Costos Esperados

Con el free tier:
- **Cloud Functions:** Primeras 2M invocaciones/mes gratis
- **Gemini API:** 15 requests/minuto gratis
- **Estimado:** $0/mes con uso moderado

Para monitorear:
https://console.cloud.google.com/billing

---

## 🔐 Seguridad

⚠️ **IMPORTANTE:**

1. **Nunca compartas tu TELEGRAM_TOKEN**
2. **Nunca compartas tu GEMINI_API_KEY**
3. **No subas .env.yaml a GitHub** (ya está en .gitignore)
4. **Usa proyectos separados para dev y prod**

---

## 📚 Recursos

- Documentación Telegram Bots: https://core.telegram.org/bots
- Google Cloud Functions: https://cloud.google.com/functions/docs
- Gemini API: https://ai.google.dev/docs
- Repositorio del proyecto: [tu repo aquí]

---

**¿Problemas?** Revisa los logs y la sección de troubleshooting.
