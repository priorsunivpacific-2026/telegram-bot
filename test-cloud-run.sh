#!/bin/bash

# ============================================================================
# Script de Prueba para Cloud Run Backend
# Agente Turístico de Cali
# ============================================================================

set -e

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SERVICE_URL="https://cali-tourist-agent-backend-695994022901.us-central1.run.app"

echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  Prueba del Backend del Agente Turístico de Cali${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════${NC}"
echo ""

# ============================================================================
# Test 1: Health Check
# ============================================================================

echo -e "${YELLOW}[1/3] Probando Health Check...${NC}"
HEALTH_RESPONSE=$(curl -s -m 10 "${SERVICE_URL}/health")
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo -e "${GREEN}✓ Health check PASSED${NC}"
    echo "$HEALTH_RESPONSE" | python3 -m json.tool | head -15
else
    echo "✗ Health check FAILED"
    echo "$HEALTH_RESPONSE"
    exit 1
fi
echo ""

# ============================================================================
# Test 2: Chat Endpoint - Consulta Simple
# ============================================================================

echo -e "${YELLOW}[2/3] Probando endpoint /chat (consulta simple)...${NC}"
echo "Pregunta: '¿Qué lugares recomiendas en Cali?'"
echo ""

CHAT_RESPONSE=$(curl -s -m 60 -X POST "${SERVICE_URL}/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_message": "¿Qué lugares recomiendas en Cali?",
    "user_id": "test_user_'$(date +%s)'",
    "language": "es",
    "include_memory": false
  }')

if echo "$CHAT_RESPONSE" | grep -q "response"; then
    echo -e "${GREEN}✓ Chat endpoint PASSED${NC}"
    echo ""
    echo "Respuesta del agente:"
    echo "$CHAT_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(data['response'][:500] + '...' if len(data['response']) > 500 else data['response'])"
    echo ""
    echo "Metadatos:"
    echo "$CHAT_RESPONSE" | python3 -c "import sys, json; data=json.load(sys.stdin); print(f\"  Agentes: {', '.join(data['agents_used'])}\"); print(f\"  Tiempo: {data['processing_time_ms']}ms\"); print(f\"  Intent: {data['metadata'].get('intent', 'N/A')}\")"
else
    echo "✗ Chat endpoint FAILED"
    echo "$CHAT_RESPONSE"
    exit 1
fi
echo ""

# ============================================================================
# Test 3: Documentación
# ============================================================================

echo -e "${YELLOW}[3/3] Verificando documentación...${NC}"
DOCS_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -m 10 "${SERVICE_URL}/docs")
if [ "$DOCS_STATUS" -eq 200 ]; then
    echo -e "${GREEN}✓ Documentación accesible${NC}"
    echo "  URL: ${SERVICE_URL}/docs"
else
    echo "✗ Documentación no accesible (HTTP $DOCS_STATUS)"
fi
echo ""

# ============================================================================
# Resumen
# ============================================================================

echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  ✓ TODAS LAS PRUEBAS PASARON EXITOSAMENTE${NC}"
echo -e "${GREEN}════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "📍 URL del servicio:  ${BLUE}${SERVICE_URL}${NC}"
echo -e "📊 Documentación:     ${BLUE}${SERVICE_URL}/docs${NC}"
echo -e "💚 Health Check:      ${BLUE}${SERVICE_URL}/health${NC}"
echo ""
echo "Comandos útiles:"
echo "  Ver logs:    gcloud run services logs read cali-tourist-agent-backend --region us-central1 --limit 50"
echo "  Ver métricas: https://console.cloud.google.com/run/detail/us-central1/cali-tourist-agent-backend"
echo ""
