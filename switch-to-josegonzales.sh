#!/bin/bash

echo "=========================================="
echo "Cambiando a cuenta josegonzales@unicauca.edu.co"
echo "=========================================="
echo ""

# Paso 1: Autenticarse
echo "PASO 1: Autenticando con josegonzales@unicauca.edu.co..."
gcloud auth login

# Paso 2: Configurar proyecto
echo ""
echo "PASO 2: Configurando proyecto travel-recomender..."
gcloud config set project travel-recomender

# Paso 3: Verificar configuración
echo ""
echo "PASO 3: Verificando configuración actual..."
echo "Cuenta activa:"
gcloud auth list --filter=status:ACTIVE --format="value(account)"
echo ""
echo "Proyecto activo:"
gcloud config get-value project
echo ""

# Paso 4: Deployment
echo "=========================================="
echo "PASO 4: Desplegando Cloud Function..."
echo "=========================================="
echo ""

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

# Verificar resultado
if [ $? -eq 0 ]; then
    echo ""
    echo "=========================================="
    echo "✅ DEPLOYMENT EXITOSO!"
    echo "=========================================="
    echo ""
    echo "Obtener URL del webhook:"
    gcloud functions describe telegram-bot-webhook --gen2 --region=us-central1 --format="value(serviceConfig.uri)"
else
    echo ""
    echo "=========================================="
    echo "❌ DEPLOYMENT FALLÓ"
    echo "=========================================="
    echo ""
    echo "Verifica los logs con:"
    echo "gcloud functions logs read telegram-bot-webhook --gen2 --region=us-central1 --limit=50"
fi
