#!/bin/bash

# ============================================================================
# Script de Verificación Pre-Deployment
# Verifica que todo esté listo antes de desplegar a GCP
# ============================================================================

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🔍 Verificación Pre-Deployment${NC}\n"

# Contador de errores
ERRORS=0
WARNINGS=0

# ============================================================================
# 1. Verificar archivos necesarios
# ============================================================================
echo -e "${YELLOW}📁 Verificando archivos necesarios...${NC}"

check_file() {
    if [ -f "$1" ]; then
        if [ -s "$1" ]; then
            echo -e "${GREEN}✅ $1 existe y no está vacío${NC}"
        else
            echo -e "${RED}❌ $1 existe pero está vacío${NC}"
            ((ERRORS++))
        fi
    else
        echo -e "${RED}❌ $1 no encontrado${NC}"
        ((ERRORS++))
    fi
}

check_file "main.py"
check_file "requirements.txt"
check_file ".env.yaml"
check_file "deploy.sh"

# ============================================================================
# 2. Verificar contenido de archivos
# ============================================================================
echo -e "\n${YELLOW}🔎 Verificando contenido de archivos...${NC}"

# Verificar que main.py tenga la función webhook
if grep -q "@functions_framework.http" main.py && grep -q "def webhook" main.py; then
    echo -e "${GREEN}✅ main.py contiene la función webhook${NC}"
else
    echo -e "${RED}❌ main.py no contiene la función webhook correctamente${NC}"
    ((ERRORS++))
fi

# Verificar que requirements.txt tenga las dependencias necesarias
if grep -q "python-telegram-bot" requirements.txt && grep -q "functions-framework" requirements.txt; then
    echo -e "${GREEN}✅ requirements.txt contiene las dependencias necesarias${NC}"
else
    echo -e "${RED}❌ requirements.txt no contiene todas las dependencias${NC}"
    ((ERRORS++))
fi

# Verificar que .env.yaml tenga el token
if grep -q "TELEGRAM_TOKEN:" .env.yaml; then
    TOKEN=$(grep "TELEGRAM_TOKEN:" .env.yaml | awk '{print $2}' | tr -d '"' | tr -d "'")
    if [ -n "$TOKEN" ] && [ ${#TOKEN} -gt 20 ]; then
        echo -e "${GREEN}✅ .env.yaml contiene TELEGRAM_TOKEN válido${NC}"
    else
        echo -e "${RED}❌ TELEGRAM_TOKEN en .env.yaml parece inválido${NC}"
        ((ERRORS++))
    fi
else
    echo -e "${RED}❌ .env.yaml no contiene TELEGRAM_TOKEN${NC}"
    ((ERRORS++))
fi

# ============================================================================
# 3. Verificar sintaxis de Python
# ============================================================================
echo -e "\n${YELLOW}🐍 Verificando sintaxis de Python...${NC}"

if command -v python3 &> /dev/null; then
    if python3 -m py_compile main.py 2>&1; then
        echo -e "${GREEN}✅ main.py tiene sintaxis válida${NC}"
    else
        echo -e "${RED}❌ main.py tiene errores de sintaxis${NC}"
        ((ERRORS++))
    fi
else
    echo -e "${YELLOW}⚠️  Python3 no encontrado, no se puede verificar sintaxis${NC}"
    ((WARNINGS++))
fi

# ============================================================================
# 4. Verificar gcloud CLI
# ============================================================================
echo -e "\n${YELLOW}☁️  Verificando Google Cloud CLI...${NC}"

if command -v gcloud &> /dev/null; then
    echo -e "${GREEN}✅ gcloud CLI está instalado${NC}"

    # Verificar autenticación
    if gcloud auth list 2>&1 | grep -q "ACTIVE"; then
        echo -e "${GREEN}✅ gcloud está autenticado${NC}"
        ACTIVE_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)" 2>&1)
        echo -e "   Cuenta activa: ${BLUE}$ACTIVE_ACCOUNT${NC}"
    else
        echo -e "${RED}❌ gcloud no está autenticado${NC}"
        echo -e "   Ejecuta: ${BLUE}gcloud auth login${NC}"
        ((ERRORS++))
    fi

    # Verificar proyecto configurado
    PROJECT=$(gcloud config get-value project 2>&1)
    if [ "$PROJECT" != "" ] && [ "$PROJECT" != "(unset)" ]; then
        echo -e "${GREEN}✅ Proyecto configurado: ${BLUE}$PROJECT${NC}"
    else
        echo -e "${YELLOW}⚠️  No hay proyecto configurado${NC}"
        echo -e "   El script deploy.sh te ayudará a seleccionar uno"
        ((WARNINGS++))
    fi
else
    echo -e "${RED}❌ gcloud CLI no está instalado${NC}"
    echo -e "   Instala desde: ${BLUE}https://cloud.google.com/sdk/docs/install${NC}"
    ((ERRORS++))
fi

# ============================================================================
# 5. Verificar formato de retorno en main.py (Cloud Functions Gen2)
# ============================================================================
echo -e "\n${YELLOW}🔄 Verificando formato de respuesta HTTP...${NC}"

if grep -q 'return ("OK", 200)' main.py || grep -q "return ('OK', 200)" main.py; then
    echo -e "${GREEN}✅ Formato de respuesta correcto para Cloud Functions Gen2${NC}"
else
    if grep -q 'return {"statusCode":' main.py; then
        echo -e "${RED}❌ Formato de respuesta es para Gen1, no Gen2${NC}"
        ((ERRORS++))
    else
        echo -e "${YELLOW}⚠️  No se pudo verificar el formato de respuesta${NC}"
        ((WARNINGS++))
    fi
fi

# ============================================================================
# 6. Verificar git
# ============================================================================
echo -e "\n${YELLOW}📋 Verificando git...${NC}"

if git status &> /dev/null; then
    echo -e "${GREEN}✅ Repositorio git inicializado${NC}"

    # Verificar si hay cambios sin commit
    if git diff --quiet && git diff --cached --quiet; then
        echo -e "${GREEN}✅ No hay cambios sin commit${NC}"
    else
        echo -e "${YELLOW}⚠️  Hay cambios sin commit${NC}"
        echo -e "   Considera hacer commit antes del deployment"
        ((WARNINGS++))
    fi
else
    echo -e "${YELLOW}⚠️  No es un repositorio git${NC}"
    ((WARNINGS++))
fi

# ============================================================================
# Resumen
# ============================================================================
echo -e "\n${BLUE}═══════════════════════════════════════${NC}"
echo -e "${BLUE}         RESUMEN DE VERIFICACIÓN${NC}"
echo -e "${BLUE}═══════════════════════════════════════${NC}"

if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✅ Todo está listo para el deployment!${NC}\n"
    echo -e "Ejecuta: ${BLUE}./deploy.sh${NC} para desplegar"
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠️  $WARNINGS advertencia(s) encontrada(s)${NC}"
    echo -e "Puedes continuar con el deployment, pero revisa las advertencias\n"
    echo -e "Ejecuta: ${BLUE}./deploy.sh${NC} para desplegar"
    exit 0
else
    echo -e "${RED}❌ $ERRORS error(es) encontrado(s)${NC}"
    if [ $WARNINGS -gt 0 ]; then
        echo -e "${YELLOW}⚠️  $WARNINGS advertencia(s) encontrada(s)${NC}"
    fi
    echo -e "\nCorrige los errores antes de intentar el deployment"
    exit 1
fi
