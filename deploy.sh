#!/bin/bash

# ============================================================================
# Script de Deployment para Bot de Telegram en Cloud Functions 2nd Gen
# ============================================================================

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuración
FUNCTION_NAME="telegram-bot-webhook"
REGION="us-central1"
RUNTIME="python312"
ENTRY_POINT="webhook"
ENV_FILE=".env.yaml"

echo -e "${GREEN}🚀 Deployment de Bot de Telegram a GCP Cloud Functions 2nd Gen${NC}\n"

# Verificar que el archivo .env.yaml existe
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${RED}❌ Error: Archivo $ENV_FILE no encontrado${NC}"
    echo "Crea el archivo con tu TELEGRAM_TOKEN"
    exit 1
fi

# Verificar que gcloud está instalado
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ Error: gcloud CLI no está instalado${NC}"
    echo "Instala desde: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Autenticación (si es necesario)
echo -e "${YELLOW}📋 Verificando autenticación...${NC}"
gcloud auth list

# Seleccionar proyecto
echo -e "\n${YELLOW}🎯 Selecciona tu proyecto GCP:${NC}"
gcloud projects list
echo -ne "\n${YELLOW}Ingresa el PROJECT_ID: ${NC}"
read PROJECT_ID
gcloud config set project $PROJECT_ID

# Habilitar APIs necesarias
echo -e "\n${YELLOW}🔧 Habilitando APIs necesarias...${NC}"
gcloud services enable cloudfunctions.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable artifactregistry.googleapis.com
gcloud services enable cloudresourcemanager.googleapis.com

# Desplegar la función
echo -e "\n${GREEN}📦 Desplegando función a Cloud Functions...${NC}"
gcloud functions deploy $FUNCTION_NAME \
    --gen2 \
    --runtime=$RUNTIME \
    --region=$REGION \
    --source=. \
    --entry-point=$ENTRY_POINT \
    --trigger-http \
    --allow-unauthenticated \
    --env-vars-file=$ENV_FILE \
    --memory=256MB \
    --timeout=60s \
    --max-instances=10

# Verificar si el deployment fue exitoso
if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}✅ Función desplegada exitosamente!${NC}"
    
    # Obtener la URL de la función
    FUNCTION_URL=$(gcloud functions describe $FUNCTION_NAME --gen2 --region=$REGION --format="value(serviceConfig.uri)")
    echo -e "\n${GREEN}🔗 URL de la función:${NC} $FUNCTION_URL"
    
    # Obtener el token de Telegram del archivo .env.yaml
    TELEGRAM_TOKEN=$(grep "TELEGRAM_TOKEN:" $ENV_FILE | awk '{print $2}' | tr -d '"')
    
    # Configurar webhook en Telegram
    echo -e "\n${YELLOW}🔗 Configurando webhook en Telegram...${NC}"
    WEBHOOK_URL="https://api.telegram.org/bot${TELEGRAM_TOKEN}/setWebhook?url=${FUNCTION_URL}"
    
    echo "URL del webhook: $FUNCTION_URL"
    echo -e "\n${YELLOW}Configurando webhook...${NC}"
    WEBHOOK_RESPONSE=$(curl -s "$WEBHOOK_URL")
    echo $WEBHOOK_RESPONSE | jq '.'
    
    # Verificar que el webhook se configuró correctamente
    if echo $WEBHOOK_RESPONSE | grep -q '"ok":true'; then
        echo -e "\n${GREEN}✅ Webhook configurado correctamente!${NC}"
        echo -e "\n${GREEN}🎉 ¡Bot listo para usar!${NC}"
        echo -e "Abre Telegram y busca tu bot para probarlo.\n"
    else
        echo -e "\n${RED}❌ Error configurando webhook${NC}"
        echo "Respuesta: $WEBHOOK_RESPONSE"
    fi
    
    # Información adicional
    echo -e "\n${YELLOW}📊 Información adicional:${NC}"
    echo "• Ver logs: gcloud functions logs read $FUNCTION_NAME --gen2 --region=$REGION --limit=50"
    echo "• Ver función en consola: https://console.cloud.google.com/functions/details/$REGION/$FUNCTION_NAME?project=$PROJECT_ID"
    echo "• Verificar webhook: curl https://api.telegram.org/bot${TELEGRAM_TOKEN}/getWebhookInfo"
    
else
    echo -e "\n${RED}❌ Error en el deployment${NC}"
    exit 1
fi