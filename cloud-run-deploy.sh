#!/bin/bash

# ============================================================================
# Script de Despliegue a Google Cloud Run
# Agente Turístico de Cali - Backend API
# ============================================================================

set -e  # Salir si hay algún error

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

# Nombre del proyecto en GCP
PROJECT_ID="${GCP_PROJECT_ID:-pacific-labs-cali}"

# Nombre del servicio en Cloud Run
SERVICE_NAME="cali-tourist-agent-backend"

# Región de despliegue (us-central1 tiene mejor pricing)
REGION="us-central1"

# Imagen de Docker
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"

# Memoria y CPU
MEMORY="2Gi"
CPU="2"

# Concurrencia (requests simultáneos por instancia)
MAX_CONCURRENCY="80"

# Timeout (máximo tiempo de ejecución)
TIMEOUT="300s"

# Mínimo y máximo de instancias
MIN_INSTANCES="0"  # Escala a cero cuando no hay tráfico
MAX_INSTANCES="10"

# ============================================================================
# FUNCIONES
# ============================================================================

print_step() {
    echo -e "${BLUE}==>${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

# ============================================================================
# VALIDACIONES PREVIAS
# ============================================================================

print_step "Validando requisitos previos..."

# Verificar que gcloud esté instalado
if ! command -v gcloud &> /dev/null; then
    print_error "gcloud CLI no está instalado"
    echo "Instala desde: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Verificar que esté autenticado
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &> /dev/null; then
    print_error "No estás autenticado en gcloud"
    echo "Ejecuta: gcloud auth login"
    exit 1
fi

# Verificar archivo .env.production
if [ ! -f ".env.production" ]; then
    print_warning "No se encontró .env.production"
    print_warning "Creando archivo de ejemplo..."
    cat > .env.production << 'EOF'
# Variables de entorno para Cloud Run
GEMINI_API_KEY=your_gemini_api_key_here
TELEGRAM_TOKEN=your_telegram_token_here
# Agregar más según necesites
EOF
    print_error "Por favor configura .env.production con tus valores reales"
    exit 1
fi

print_success "Requisitos validados"

# ============================================================================
# CONFIGURAR PROYECTO
# ============================================================================

print_step "Configurando proyecto GCP..."

gcloud config set project ${PROJECT_ID}
print_success "Proyecto configurado: ${PROJECT_ID}"

# ============================================================================
# HABILITAR APIs NECESARIAS
# ============================================================================

print_step "Habilitando APIs de GCP..."

gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com

print_success "APIs habilitadas"

# ============================================================================
# BUILD DE LA IMAGEN DOCKER
# ============================================================================

print_step "Construyendo imagen Docker..."

# Cloud Build es más rápido que build local + push
gcloud builds submit --tag ${IMAGE_NAME} .

print_success "Imagen construida: ${IMAGE_NAME}"

# ============================================================================
# PREPARAR VARIABLES DE ENTORNO
# ============================================================================

print_step "Preparando variables de entorno..."

# Leer .env.production y convertir a formato --set-env-vars
ENV_VARS=""
while IFS='=' read -r key value; do
    # Ignorar líneas vacías y comentarios
    if [[ ! -z "$key" ]] && [[ ! "$key" =~ ^#.* ]]; then
        # Remover espacios y comillas
        key=$(echo "$key" | xargs)
        value=$(echo "$value" | xargs | sed 's/^["'\'']\|["'\'']$//g')

        if [ ! -z "$ENV_VARS" ]; then
            ENV_VARS="${ENV_VARS},"
        fi
        ENV_VARS="${ENV_VARS}${key}=${value}"
    fi
done < .env.production

print_success "Variables de entorno preparadas"

# ============================================================================
# DESPLEGAR A CLOUD RUN
# ============================================================================

print_step "Desplegando a Cloud Run..."

gcloud run deploy ${SERVICE_NAME} \
    --image ${IMAGE_NAME} \
    --region ${REGION} \
    --platform managed \
    --allow-unauthenticated \
    --memory ${MEMORY} \
    --cpu ${CPU} \
    --timeout ${TIMEOUT} \
    --concurrency ${MAX_CONCURRENCY} \
    --min-instances ${MIN_INSTANCES} \
    --max-instances ${MAX_INSTANCES} \
    --set-env-vars "${ENV_VARS}" \
    --port 8080

print_success "Despliegue completado"

# ============================================================================
# OBTENER URL DEL SERVICIO
# ============================================================================

print_step "Obteniendo URL del servicio..."

SERVICE_URL=$(gcloud run services describe ${SERVICE_NAME} \
    --region ${REGION} \
    --format 'value(status.url)')

print_success "Servicio desplegado exitosamente!"
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🎉 DESPLIEGUE EXITOSO${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "📍 URL del servicio:  ${BLUE}${SERVICE_URL}${NC}"
echo -e "📊 Documentación API: ${BLUE}${SERVICE_URL}/docs${NC}"
echo -e "💚 Health Check:      ${BLUE}${SERVICE_URL}/health${NC}"
echo ""
echo -e "${YELLOW}Comandos útiles:${NC}"
echo -e "  Ver logs:           ${BLUE}gcloud run services logs read ${SERVICE_NAME} --region ${REGION}${NC}"
echo -e "  Ver detalles:       ${BLUE}gcloud run services describe ${SERVICE_NAME} --region ${REGION}${NC}"
echo -e "  Actualizar:         ${BLUE}./cloud-run-deploy.sh${NC}"
echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# ============================================================================
# TEST BÁSICO
# ============================================================================

print_step "Ejecutando test básico..."

HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" ${SERVICE_URL}/health)

if [ "$HTTP_CODE" == "200" ]; then
    print_success "Health check pasó correctamente (HTTP $HTTP_CODE)"
else
    print_warning "Health check retornó código HTTP $HTTP_CODE"
fi

# ============================================================================
# MOSTRAR PRÓXIMOS PASOS
# ============================================================================

echo ""
echo -e "${YELLOW}📋 Próximos pasos:${NC}"
echo ""
echo "1. Probar el endpoint /chat:"
echo -e "   ${BLUE}curl -X POST ${SERVICE_URL}/chat \\${NC}"
echo -e "   ${BLUE}  -H 'Content-Type: application/json' \\${NC}"
echo -e "   ${BLUE}  -d '{\"user_message\": \"Hola\", \"user_id\": \"test_user\", \"language\": \"es\"}'${NC}"
echo ""
echo "2. Ver documentación interactiva:"
echo -e "   ${BLUE}${SERVICE_URL}/docs${NC}"
echo ""
echo "3. Configurar webhook de Telegram (si aplica):"
echo -e "   ${BLUE}curl https://api.telegram.org/bot<TOKEN>/setWebhook?url=${SERVICE_URL}/webhook${NC}"
echo ""
