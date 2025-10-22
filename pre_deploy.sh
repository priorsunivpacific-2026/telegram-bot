#!/bin/bash
# Pre-Deploy Validation Script
# =============================
# Valida que el codigo este listo para deploy

set -e  # Exit on error

echo "============================================================"
echo "           PRE-DEPLOY VALIDATION - BOT TURISTICO           "
echo "============================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0

# 1. Check Python syntax
echo -e "${YELLOW}[1/6] Checking Python syntax...${NC}"
python3 -m py_compile main.py && echo -e "${GREEN}✓ main.py${NC}" || { echo -e "${RED}✗ main.py${NC}"; ERRORS=$((ERRORS+1)); }
python3 -m py_compile mcp_orchestrator.py && echo -e "${GREEN}✓ mcp_orchestrator.py${NC}" || { echo -e "${RED}✗ mcp_orchestrator.py${NC}"; ERRORS=$((ERRORS+1)); }
python3 -m py_compile gemini_client.py && echo -e "${GREEN}✓ gemini_client.py${NC}" || { echo -e "${RED}✗ gemini_client.py${NC}"; ERRORS=$((ERRORS+1)); }
python3 -m py_compile knowledge_base.py && echo -e "${GREEN}✓ knowledge_base.py${NC}" || { echo -e "${RED}✗ knowledge_base.py${NC}"; ERRORS=$((ERRORS+1)); }
python3 -m py_compile database.py && echo -e "${GREEN}✓ database.py${NC}" || { echo -e "${RED}✗ database.py${NC}"; ERRORS=$((ERRORS+1)); }
python3 -m py_compile translations.py && echo -e "${GREEN}✓ translations.py${NC}" || { echo -e "${RED}✗ translations.py${NC}"; ERRORS=$((ERRORS+1)); }
echo ""

# 2. Check required files exist
echo -e "${YELLOW}[2/6] Checking required files...${NC}"
for file in main.py requirements.txt .env.yaml; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓ $file exists${NC}"
    else
        echo -e "${RED}✗ $file missing${NC}"
        ERRORS=$((ERRORS+1))
    fi
done
echo ""

# 3. Check requirements.txt
echo -e "${YELLOW}[3/6] Checking requirements.txt...${NC}"
if grep -q "python-telegram-bot" requirements.txt; then
    echo -e "${GREEN}✓ python-telegram-bot listed${NC}"
else
    echo -e "${RED}✗ python-telegram-bot missing${NC}"
    ERRORS=$((ERRORS+1))
fi

if grep -q "google-generativeai" requirements.txt; then
    echo -e "${GREEN}✓ google-generativeai listed${NC}"
else
    echo -e "${RED}✗ google-generativeai missing${NC}"
    ERRORS=$((ERRORS+1))
fi
echo ""

# 4. Check environment variables in .env.yaml
echo -e "${YELLOW}[4/6] Checking .env.yaml...${NC}"
if grep -q "TELEGRAM_TOKEN" .env.yaml; then
    echo -e "${GREEN}✓ TELEGRAM_TOKEN present${NC}"
else
    echo -e "${RED}✗ TELEGRAM_TOKEN missing${NC}"
    ERRORS=$((ERRORS+1))
fi

if grep -q "GEMINI_API_KEY" .env.yaml; then
    echo -e "${GREEN}✓ GEMINI_API_KEY present${NC}"
else
    echo -e "${RED}✗ GEMINI_API_KEY missing${NC}"
    ERRORS=$((ERRORS+1))
fi
echo ""

# 5. Check for common issues
echo -e "${YELLOW}[5/6] Checking for common issues...${NC}"

# Check no print statements in main code (use logger)
if grep -n "print(" main.py | grep -v "#" | grep -v "logger"; then
    echo -e "${YELLOW}⚠ Found print() statements - use logger instead${NC}"
else
    echo -e "${GREEN}✓ No problematic print() statements${NC}"
fi

# Check no TODO comments
TODO_COUNT=$(grep -r "TODO" --include="*.py" | wc -l)
if [ "$TODO_COUNT" -gt 0 ]; then
    echo -e "${YELLOW}⚠ Found $TODO_COUNT TODO comments${NC}"
else
    echo -e "${GREEN}✓ No TODO comments${NC}"
fi
echo ""

# 6. Git status
echo -e "${YELLOW}[6/6] Checking git status...${NC}"
if git diff --quiet; then
    echo -e "${GREEN}✓ No uncommitted changes${NC}"
else
    echo -e "${YELLOW}⚠ You have uncommitted changes${NC}"
    git status --short
fi
echo ""

# Summary
echo "============================================================"
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✓ ALL CHECKS PASSED - READY FOR DEPLOY${NC}"
    echo "============================================================"
    echo ""
    echo "Run deploy with:"
    echo "  bash deploy.sh"
    exit 0
else
    echo -e "${RED}✗ $ERRORS ERRORS FOUND - FIX BEFORE DEPLOY${NC}"
    echo "============================================================"
    exit 1
fi
