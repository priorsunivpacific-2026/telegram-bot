# Instrucciones de Deployment - Bot de Telegram

## Estado del Proyecto

Todos los archivos necesarios han sido corregidos y están listos para el deployment:

- ✅ [main.py](main.py) - Código completo del bot con todos los handlers
- ✅ [requirements.txt](requirements.txt) - Dependencias necesarias
- ✅ [deploy.sh](deploy.sh) - Script automatizado de deployment
- ✅ [.env.yaml](.env.yaml) - Variables de entorno (TELEGRAM_TOKEN)
- ✅ [.gcloudignore](.gcloudignore) - Archivos excluidos del deploy

## Problemas Corregidos

### 1. Archivos vacíos
**Problema:** `main.py` y `requirements.txt` estaban vacíos (0 bytes)
**Solución:** Restaurados con contenido completo

### 2. Formato de respuesta HTTP incorrecto
**Problema:** Se usaba formato de Cloud Functions Gen1: `{"statusCode": X, "body": Y}`
**Solución:** Cambiado a formato Gen2: `(body, status_code)`

### 3. Dependencias
**Agregadas:**
```
python-telegram-bot==20.7
functions-framework==3.5.0
```

## Pasos para Deployment

### Opción 1: Script Automático (Recomendado)

```bash
chmod +x deploy.sh
./deploy.sh
```

El script te guiará por:
1. Selección del proyecto GCP
2. Habilitación de APIs necesarias
3. Deployment de la función
4. Configuración automática del webhook

### Opción 2: Comandos Manuales

#### Paso 1: Configurar proyecto
```bash
# Ver proyectos disponibles
gcloud projects list

# Configurar proyecto
gcloud config set project YOUR_PROJECT_ID
```

#### Paso 2: Habilitar APIs
```bash
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
```

#### Paso 3: Desplegar función
```bash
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

#### Paso 4: Obtener URL de la función
```bash
gcloud functions describe telegram-bot-webhook \
    --gen2 \
    --region=us-central1 \
    --format="value(serviceConfig.uri)"
```

#### Paso 5: Configurar webhook de Telegram
```bash
# Reemplaza FUNCTION_URL con la URL obtenida en el paso anterior
curl "https://api.telegram.org/bot8167577730:AAHFUmVDegtKw02mWeEtqs4umTb-zhZavTc/setWebhook?url=FUNCTION_URL"
```

#### Paso 6: Verificar webhook
```bash
curl "https://api.telegram.org/bot8167577730:AAHFUmVDegtKw02mWeEtqs4umTb-zhZavTc/getWebhookInfo"
```

## Verificar Logs

Una vez desplegado, puedes ver los logs con:

```bash
gcloud functions logs read telegram-bot-webhook \
    --gen2 \
    --region=us-central1 \
    --limit=50
```

## Comandos del Bot

Una vez configurado, el bot responderá a:

- `/start` - Mensaje de bienvenida
- `/help` - Ver ayuda
- `/info` - Información del bot
- `/button` - Ver botones inline
- `/echo [texto]` - Repetir texto
- Mensajes de texto normales con respuestas automáticas

## Troubleshooting

### Error: "Project not set"
```bash
gcloud config set project YOUR_PROJECT_ID
```

### Error: "APIs not enabled"
Ejecuta los comandos del Paso 2 para habilitar las APIs

### Error: "Authentication required"
```bash
gcloud auth login
gcloud auth application-default login
```

### Webhook no funciona
1. Verifica que la función esté desplegada: `gcloud functions list`
2. Verifica que el webhook esté configurado con `getWebhookInfo`
3. Revisa los logs de la función

## Arquitectura

```
Telegram → Webhook → Cloud Function → Bot Handlers → Response → Telegram
```

La función `webhook()` en [main.py:169](main.py#L169) recibe las actualizaciones de Telegram vía HTTP POST, las procesa con los handlers correspondientes y responde.

## Costos Estimados

Con el plan gratuito de GCP:
- 2 millones de invocaciones/mes gratis
- 400,000 GB-segundos de tiempo de cómputo gratis
- Este bot debería mantenerse en el tier gratuito con uso moderado

## Commits Realizados

1. **fix: Restaurar archivos principales** (commit 31a08a8)
   - Restaurar main.py y requirements.txt
   - Eliminar archivo con typo (requeriments.txt)

2. **fix: Corregir formato de respuesta HTTP** (commit 6053f81)
   - Cambiar de dict a tupla para Cloud Functions Gen2
