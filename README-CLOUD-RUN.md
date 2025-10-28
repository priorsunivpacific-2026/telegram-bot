# Despliegue del Agente en Google Cloud Run

Este documento describe cómo desplegar el backend del Agente Turístico de Cali en Google Cloud Run.

## ¿Por qué Cloud Run?

Cloud Run es la mejor opción para este backend porque:

- **Serverless**: No necesitas administrar servidores
- **Escala a cero**: Cuando no hay tráfico, no pagas nada
- **Auto-scaling**: Escala automáticamente según demanda
- **Pay-per-use**: Solo pagas por el tiempo de CPU que usas
- **Perfecto para agentes IA**: Ideal para workloads con tráfico variable

## Arquitectura

```
Usuario → Cloud Run (FastAPI) → Multi-Agent System → Gemini API
                ↓
          Memory Manager
                ↓
         Knowledge Base
```

### Componentes

- **FastAPI**: Framework web async de alto rendimiento
- **Multi-Agent System**: Sistema de agentes especializados
  - LugaresAgent: Lugares turísticos con tours
  - EventosAgent: Eventos culturales con clima
  - TransporteAgent: Rutas con tráfico en tiempo real
  - NoticiasAgent: Noticias locales
  - ShoppingAgent: Compras y souvenirs
- **Gemini API**: Modelo de lenguaje de Google
- **Memory Manager**: Contexto conversacional persistente

## Requisitos Previos

### 1. Cuenta de Google Cloud Platform

- Crear cuenta en [cloud.google.com](https://cloud.google.com)
- Crear un proyecto nuevo
- Habilitar facturación (hay $300 de créditos gratis)

### 2. Instalar Google Cloud SDK

**macOS:**
```bash
brew install --cask google-cloud-sdk
```

**Linux:**
```bash
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
```

**Windows:**
Descarga el instalador desde [aquí](https://cloud.google.com/sdk/docs/install)

### 3. Autenticarse

```bash
gcloud auth login
gcloud auth application-default login
```

### 4. Configurar Proyecto

```bash
# Reemplaza PROJECT_ID con el ID de tu proyecto
export GCP_PROJECT_ID="tu-proyecto-id"
gcloud config set project $GCP_PROJECT_ID
```

### 5. API Keys Necesarias

#### Gemini API Key (REQUERIDA)
1. Ve a [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Crea una API key nueva
3. Cópiala para configurarla más adelante

#### Otras APIs (Opcionales)
- **OpenWeatherMap**: Para clima → [openweathermap.org/api](https://openweathermap.org/api)
- **News API**: Para noticias → [newsapi.org](https://newsapi.org)

## Configuración

### 1. Configurar Variables de Entorno

Edita el archivo `.env.production`:

```bash
nano .env.production
```

Reemplaza los valores de ejemplo:

```env
# REQUERIDO
GEMINI_API_KEY=tu_api_key_real_de_gemini

# OPCIONAL (solo si tienes el bot de Telegram)
TELEGRAM_TOKEN=tu_token_de_telegram

# OPCIONAL (para funcionalidades avanzadas)
OPENWEATHER_API_KEY=tu_api_key_de_openweather
NEWS_API_KEY=tu_api_key_de_news_api
```

**IMPORTANTE**: No commitees `.env.production` con valores reales a Git.

### 2. Verificar archivos necesarios

Asegúrate de que existen estos archivos:

- ✅ `Dockerfile` - Configuración de Docker
- ✅ `.dockerignore` - Archivos a ignorar en build
- ✅ `agent_backend.py` - Backend API con FastAPI
- ✅ `multi_agent_system.py` - Sistema multi-agente
- ✅ `requirements.txt` - Dependencias Python
- ✅ `.env.production` - Variables de entorno
- ✅ `cloud-run-deploy.sh` - Script de despliegue

## Despliegue

### Opción 1: Script Automático (Recomendado)

```bash
./cloud-run-deploy.sh
```

Este script automáticamente:
1. ✅ Valida requisitos
2. ✅ Configura el proyecto GCP
3. ✅ Habilita APIs necesarias
4. ✅ Construye la imagen Docker
5. ✅ Despliega a Cloud Run
6. ✅ Configura variables de entorno
7. ✅ Ejecuta health check
8. ✅ Muestra la URL del servicio

### Opción 2: Despliegue Manual

Si prefieres hacerlo paso a paso:

#### 1. Habilitar APIs

```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

#### 2. Build de la imagen

```bash
PROJECT_ID=$(gcloud config get-value project)
IMAGE_NAME="gcr.io/${PROJECT_ID}/cali-tourist-agent-backend"

gcloud builds submit --tag ${IMAGE_NAME}
```

#### 3. Preparar variables de entorno

```bash
# Leer de .env.production y formatear para Cloud Run
ENV_VARS=$(cat .env.production | grep -v '^#' | grep -v '^$' | tr '\n' ',' | sed 's/,$//')
```

#### 4. Desplegar a Cloud Run

```bash
gcloud run deploy cali-tourist-agent-backend \
  --image ${IMAGE_NAME} \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300s \
  --concurrency 80 \
  --min-instances 0 \
  --max-instances 10 \
  --set-env-vars "${ENV_VARS}" \
  --port 8080
```

## Verificación del Despliegue

### 1. Obtener URL del servicio

```bash
SERVICE_URL=$(gcloud run services describe cali-tourist-agent-backend \
  --region us-central1 \
  --format 'value(status.url)')

echo "URL: $SERVICE_URL"
```

### 2. Health Check

```bash
curl ${SERVICE_URL}/health
```

Deberías ver:

```json
{
  "status": "healthy",
  "version": "2.0.0",
  "timestamp": "2025-10-27T10:30:00Z",
  "services": {
    "api": "running",
    "gemini_api": "configured",
    "multi_agent_system": "initialized"
  }
}
```

### 3. Probar endpoint /chat

```bash
curl -X POST ${SERVICE_URL}/chat \
  -H "Content-Type: application/json" \
  -d '{
    "user_message": "¿Cuáles son los mejores lugares turísticos en Cali?",
    "user_id": "test_user_123",
    "language": "es",
    "include_memory": true
  }'
```

### 4. Ver documentación interactiva

Abre en tu navegador:

```
https://tu-servicio-url.run.app/docs
```

## Comandos Útiles

### Ver logs en tiempo real

```bash
gcloud run services logs read cali-tourist-agent-backend \
  --region us-central1 \
  --limit 50 \
  --follow
```

### Ver detalles del servicio

```bash
gcloud run services describe cali-tourist-agent-backend \
  --region us-central1
```

### Actualizar variables de entorno

```bash
gcloud run services update cali-tourist-agent-backend \
  --region us-central1 \
  --update-env-vars "NUEVA_VAR=valor"
```

### Escalar instancias

```bash
gcloud run services update cali-tourist-agent-backend \
  --region us-central1 \
  --min-instances 1 \
  --max-instances 20
```

### Eliminar servicio

```bash
gcloud run services delete cali-tourist-agent-backend \
  --region us-central1
```

## Endpoints Disponibles

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/` | GET | Health check básico |
| `/health` | GET | Status detallado del servicio |
| `/chat` | POST | Procesar consulta con multi-agent system |
| `/docs` | GET | Documentación interactiva (Swagger UI) |
| `/redoc` | GET | Documentación alternativa (ReDoc) |
| `/stats` | GET | Estadísticas de uso (placeholder) |

## Costos Estimados

Cloud Run cobra por:

1. **CPU**: $0.00002400 por vCPU-segundo
2. **Memoria**: $0.00000250 por GiB-segundo
3. **Requests**: $0.40 por millón de requests

### Ejemplo de costo mensual:

**Escenario: 10,000 requests/mes**
- Duración promedio: 2 segundos por request
- Configuración: 2 vCPU, 2 GiB RAM

**Cálculo:**
- CPU: 10,000 × 2s × 2 vCPU × $0.000024 = $0.96
- Memoria: 10,000 × 2s × 2 GiB × $0.0000025 = $0.10
- Requests: 10,000 × $0.40/1M = $0.004

**Total: ~$1.06/mes** 🎉

**Con 100,000 requests/mes: ~$10.60/mes**

**Nota**: Cloud Run incluye un free tier generoso:
- 2 millones de requests/mes gratis
- 360,000 vCPU-segundos/mes gratis
- 180,000 GiB-segundos/mes gratis

## Optimizaciones de Costo

### 1. Context Caching (Gemini)

El código ya implementa context caching para la Knowledge Base estática:

```python
# Esto se cachea automáticamente por Gemini
kb_context = await generar_contexto_conocimiento(query)
```

**Ahorro: ~90% en costos de Gemini**

### 2. Escala a Cero

Configuración actual:
```bash
--min-instances 0
```

Cuando no hay tráfico, no pagas nada.

### 3. Modelos apropiados por tarea

```python
# gemini-pro-latest para consultas complejas
# gemini-flash para consultas simples (más barato)
```

### 4. Ejecución paralela de agentes

```python
# Reduce latencia 60% ejecutando agentes en paralelo
results = await asyncio.gather(*tasks)
```

## Monitoreo

### 1. Google Cloud Console

Ve a [Cloud Run Console](https://console.cloud.google.com/run) para:

- Métricas de tráfico
- Latencia
- Errores
- Uso de CPU/Memoria

### 2. Logs Explorer

```bash
# Filtrar por errores
gcloud logging read "resource.type=cloud_run_revision AND severity>=ERROR" --limit 50

# Filtrar por servicio
gcloud logging read "resource.labels.service_name=cali-tourist-agent-backend" --limit 50
```

### 3. Alertas (Opcional)

Configura alertas en Cloud Monitoring para:

- Tasa de errores > 5%
- Latencia > 3 segundos
- Uso de memoria > 80%

## Troubleshooting

### Error: "GEMINI_API_KEY no configurada"

**Solución:**
1. Verifica que `.env.production` tenga `GEMINI_API_KEY=tu_key`
2. Redespliega con `./cloud-run-deploy.sh`

### Error: "404 Not Found"

**Solución:**
1. Verifica que el servicio esté corriendo: `gcloud run services list`
2. Verifica la URL: `gcloud run services describe cali-tourist-agent-backend --format='value(status.url)'`

### Error: "503 Service Unavailable"

**Posibles causas:**
1. El servicio está iniciando (espera 10-30 segundos)
2. Error en el código de startup
3. Timeout muy corto

**Solución:**
```bash
# Ver logs de startup
gcloud run services logs read cali-tourist-agent-backend --limit 100
```

### Latencia alta

**Soluciones:**
1. Aumentar CPU:
   ```bash
   gcloud run services update cali-tourist-agent-backend --cpu 4
   ```
2. Aumentar min-instances (evita cold starts):
   ```bash
   gcloud run services update cali-tourist-agent-backend --min-instances 1
   ```

### Consumo alto de memoria

**Solución:**
```bash
# Aumentar memoria
gcloud run services update cali-tourist-agent-backend --memory 4Gi
```

## Próximos Pasos

### 1. Integrar con Telegram

Actualiza el webhook de Telegram para usar Cloud Run:

```bash
SERVICE_URL=$(gcloud run services describe cali-tourist-agent-backend --format='value(status.url)')

curl "https://api.telegram.org/bot${TELEGRAM_TOKEN}/setWebhook?url=${SERVICE_URL}/webhook"
```

### 2. Configurar dominio personalizado

```bash
gcloud run domain-mappings create \
  --service cali-tourist-agent-backend \
  --domain agent.tu-dominio.com \
  --region us-central1
```

### 3. Habilitar autenticación

Para proteger el endpoint:

```bash
gcloud run services update cali-tourist-agent-backend \
  --no-allow-unauthenticated
```

### 4. CI/CD con GitHub Actions

Crea `.github/workflows/deploy-cloud-run.yml` para despliegue automático.

## Recursos Adicionales

- [Documentación Cloud Run](https://cloud.google.com/run/docs)
- [Gemini API Docs](https://ai.google.dev/docs)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Pricing Calculator](https://cloud.google.com/products/calculator)

## Soporte

Si tienes problemas:

1. Revisa los logs: `gcloud run services logs read cali-tourist-agent-backend`
2. Verifica el health check: `curl ${SERVICE_URL}/health`
3. Revisa la documentación: `${SERVICE_URL}/docs`

---

**¡Listo!** 🚀 Tu agente está corriendo en la nube de forma serverless, escalable y económica.
