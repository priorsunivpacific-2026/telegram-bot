#!/bin/bash
# Safe Deploy Script - Bot Turistico de Cali

set -e

echo "Running pre-deploy validation..."
bash pre_deploy.sh || { echo "Pre-deploy failed!"; exit 1; }

echo "Deploying to GCP..."

TELEGRAM_TOKEN=$(grep "TELEGRAM_TOKEN:" .env.yaml | cut -d'"' -f2)

gcloud functions deploy telegram-bot-webhook \
    --gen2 \
    --runtime=python311 \
    --region=us-central1 \
    --source=. \
    --entry-point=webhook \
    --trigger-http \
    --allow-unauthenticated \
    --timeout=60s \
    --set-env-vars \
TELEGRAM_TOKEN="$TELEGRAM_TOKEN",\
GEMINI_API_KEY="AIzaSyAVkKzumoJKwsxzcyj9jwjbgvfR9bmetBI",\
BOT_NAME="CaliTurismoAgente",\
DEFAULT_LANGUAGE="es",\
GEMINI_MODEL="gemini-pro-latest",\
GEMINI_TEMPERATURE="0.7",\
GEMINI_MAX_TOKENS="2048",\
USE_MULTI_AGENT="true"

echo "✅ Deploy completed!"
