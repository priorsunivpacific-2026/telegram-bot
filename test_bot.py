#!/usr/bin/env python3
"""
Suite de Tests para Bot Turistico de Cali
=========================================

Tests completos antes de deploy:
1. Imports y sintaxis
2. MCP Orchestrator
3. Knowledge Base
4. Database
5. Translations
6. Gemini Client (mock)

USAGE:
    python3 test_bot.py

EXIT CODES:
    0 = Todos los tests pasaron
    1 = Algun test fallo
"""

import sys
import os
import asyncio
from typing import List, Dict

# Colores para output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text: str):
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{text.center(60)}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.END}\n")

def print_test(test_name: str):
    print(f"{Colors.YELLOW}▶ Testing: {test_name}{Colors.END}")

def print_pass(message: str):
    print(f"{Colors.GREEN}  ✓ {message}{Colors.END}")

def print_fail(message: str):
    print(f"{Colors.RED}  ✗ {message}{Colors.END}")

def print_info(message: str):
    print(f"  ℹ {message}")

# ============================================================================
# TEST 1: IMPORTS Y SINTAXIS
# ============================================================================

def test_imports():
    """Verificar que todos los modulos se pueden importar"""
    print_header("TEST 1: IMPORTS Y SINTAXIS")

    errors = []

    # Test 1.1: MCP Orchestrator
    print_test("Import mcp_orchestrator")
    try:
        from mcp_orchestrator import (
            get_orchestrator,
            UserContext,
            IntentType,
            ToolType,
            OrchestrationResult
        )
        print_pass("mcp_orchestrator importado correctamente")
    except Exception as e:
        print_fail(f"Error importando mcp_orchestrator: {e}")
        errors.append(str(e))

    # Test 1.2: Knowledge Base
    print_test("Import knowledge_base")
    try:
        from knowledge_base import (
            generar_contexto_conocimiento,
            LUGARES_TURISTICOS,
            EVENTOS
        )
        print_pass("knowledge_base importado correctamente")
    except Exception as e:
        print_fail(f"Error importando knowledge_base: {e}")
        errors.append(str(e))

    # Test 1.3: Database
    print_test("Import database")
    try:
        from database import (
            get_or_create_user,
            save_message,
            get_conversation_history
        )
        print_pass("database importado correctamente")
    except Exception as e:
        print_fail(f"Error importando database: {e}")
        errors.append(str(e))

    # Test 1.4: Translations
    print_test("Import translations")
    try:
        from translations import get_text, SUPPORTED_LANGUAGES
        print_pass("translations importado correctamente")
    except Exception as e:
        print_fail(f"Error importando translations: {e}")
        errors.append(str(e))

    # Test 1.5: Gemini Client
    print_test("Import gemini_client")
    try:
        from gemini_client import GeminiClient
        print_pass("gemini_client importado correctamente")
    except Exception as e:
        print_fail(f"Error importando gemini_client: {e}")
        errors.append(str(e))

    return len(errors) == 0, errors

# ============================================================================
# TEST 2: MCP ORCHESTRATOR
# ============================================================================

def test_mcp_orchestrator():
    """Verificar funcionalidad del MCP Orchestrator"""
    print_header("TEST 2: MCP ORCHESTRATOR")

    errors = []

    try:
        from mcp_orchestrator import get_orchestrator, IntentType

        orchestrator = get_orchestrator()

        # Test 2.1: Intent Detection
        print_test("Intent Detection")

        test_cases = [
            ("Que lugares turisticos me recomiendas", IntentType.LUGARES_TURISTICOS),
            ("Donde puedo comer", IntentType.GASTRONOMIA),
            ("Que eventos hay", IntentType.EVENTOS),
            ("Necesito ayuda emergencia", IntentType.EMERGENCIA),
            ("Hola como estas", IntentType.SALUDO)
        ]

        for message, expected_intent in test_cases:
            intent, confidence = orchestrator.detect_intent(message)
            if intent == expected_intent:
                print_pass(f"'{message[:30]}...' → {intent.value} (conf: {confidence:.2f})")
            else:
                print_fail(f"'{message[:30]}...' → Expected {expected_intent.value}, got {intent.value}")
                errors.append(f"Intent detection failed for: {message}")

        # Test 2.2: Tool Selection
        print_test("Tool Selection")

        for intent in [IntentType.LUGARES_TURISTICOS, IntentType.EVENTOS, IntentType.EMERGENCIA]:
            tools = orchestrator.select_tools(intent)
            if len(tools) > 0:
                print_pass(f"{intent.value} → {len(tools)} tools")
            else:
                print_fail(f"{intent.value} → No tools selected")
                errors.append(f"No tools for intent: {intent.value}")

    except Exception as e:
        print_fail(f"Error en MCP tests: {e}")
        errors.append(str(e))

    return len(errors) == 0, errors

# ============================================================================
# TEST 3: KNOWLEDGE BASE
# ============================================================================

def test_knowledge_base():
    """Verificar knowledge base"""
    print_header("TEST 3: KNOWLEDGE BASE")

    errors = []

    try:
        from knowledge_base import LUGARES_TURISTICOS, EVENTOS

        # Test 3.1: Lugares turisticos
        print_test("Lugares Turisticos")

        if len(LUGARES_TURISTICOS) > 0:
            print_pass(f"{len(LUGARES_TURISTICOS)} lugares turisticos en base de datos")

            # Verificar que tienen GPS y Google Maps
            lugares_con_gps = sum(1 for l in LUGARES_TURISTICOS.values() if 'gps' in l)
            lugares_con_maps = sum(1 for l in LUGARES_TURISTICOS.values() if 'google_maps' in l)

            print_info(f"{lugares_con_gps}/{len(LUGARES_TURISTICOS)} con coordenadas GPS")
            print_info(f"{lugares_con_maps}/{len(LUGARES_TURISTICOS)} con Google Maps")

            if lugares_con_gps < len(LUGARES_TURISTICOS):
                print_fail(f"Faltan {len(LUGARES_TURISTICOS) - lugares_con_gps} lugares sin GPS")
                errors.append("Lugares sin GPS")
        else:
            print_fail("No hay lugares turisticos")
            errors.append("LUGARES_TURISTICOS vacio")

        # Test 3.2: Eventos
        print_test("Eventos")

        if len(EVENTOS) > 0:
            print_pass(f"{len(EVENTOS)} eventos en base de datos")
        else:
            print_fail("No hay eventos")
            errors.append("EVENTOS vacio")

    except Exception as e:
        print_fail(f"Error en Knowledge Base tests: {e}")
        errors.append(str(e))

    return len(errors) == 0, errors

# ============================================================================
# TEST 4: TRANSLATIONS
# ============================================================================

def test_translations():
    """Verificar sistema de traducciones"""
    print_header("TEST 4: TRANSLATIONS")

    errors = []

    try:
        from translations import get_text, SUPPORTED_LANGUAGES, TRANSLATIONS

        # Test 4.1: Idiomas soportados
        print_test("Idiomas Soportados")

        print_info(f"Idiomas: {', '.join(SUPPORTED_LANGUAGES)}")

        if 'es' in SUPPORTED_LANGUAGES and 'en' in SUPPORTED_LANGUAGES:
            print_pass("Español e Inglés soportados")
        else:
            print_fail("Faltan idiomas requeridos")
            errors.append("ES o EN no soportado")

        # Test 4.2: Traducciones completas
        print_test("Completitud de Traducciones")

        es_keys = set(TRANSLATIONS.get('es', {}).keys())
        en_keys = set(TRANSLATIONS.get('en', {}).keys())

        print_info(f"Claves ES: {len(es_keys)}")
        print_info(f"Claves EN: {len(en_keys)}")

        missing_in_en = es_keys - en_keys
        if missing_in_en:
            print_fail(f"Faltan {len(missing_in_en)} traducciones en EN")
            errors.append(f"Traducciones faltantes: {list(missing_in_en)[:5]}")
        else:
            print_pass("Todas las claves traducidas")

        # Test 4.3: Textos clave existen
        print_test("Textos Clave")

        key_texts = ['welcome_greeting', 'help_title', 'language_select']
        for key in key_texts:
            es_text = get_text(key, 'es')
            en_text = get_text(key, 'en')

            if es_text and en_text:
                print_pass(f"'{key}' existe en ES/EN")
            else:
                print_fail(f"'{key}' faltante")
                errors.append(f"Texto faltante: {key}")

    except Exception as e:
        print_fail(f"Error en Translations tests: {e}")
        errors.append(str(e))

    return len(errors) == 0, errors

# ============================================================================
# TEST 5: ENVIRONMENT VARIABLES
# ============================================================================

def test_environment():
    """Verificar variables de entorno necesarias"""
    print_header("TEST 5: ENVIRONMENT VARIABLES")

    errors = []

    # Variables requeridas
    required_vars = {
        'TELEGRAM_TOKEN': 'Token del bot de Telegram',
        'GEMINI_API_KEY': 'API Key de Google Gemini'
    }

    # Variables opcionales
    optional_vars = {
        'DEFAULT_LANGUAGE': 'es',
        'GEMINI_MODEL': 'gemini-pro-latest',
        'GEMINI_TEMPERATURE': '0.7',
        'GEMINI_MAX_TOKENS': '512'
    }

    # Check required
    print_test("Variables Requeridas")
    for var, desc in required_vars.items():
        value = os.environ.get(var)
        if value:
            masked = value[:8] + '...' if len(value) > 8 else value
            print_pass(f"{var} = {masked}")
        else:
            print_fail(f"{var} no configurada ({desc})")
            errors.append(f"{var} faltante")

    # Check optional
    print_test("Variables Opcionales")
    for var, default in optional_vars.items():
        value = os.environ.get(var, default)
        print_info(f"{var} = {value}")

    return len(errors) == 0, errors

# ============================================================================
# TEST 6: SYNTAX CHECK
# ============================================================================

def test_syntax():
    """Verificar sintaxis de Python en archivos clave"""
    print_header("TEST 6: SYNTAX CHECK")

    errors = []

    files_to_check = [
        'main.py',
        'mcp_orchestrator.py',
        'gemini_client.py',
        'knowledge_base.py',
        'database.py',
        'translations.py'
    ]

    import py_compile

    for filename in files_to_check:
        print_test(f"Syntax: {filename}")
        try:
            py_compile.compile(filename, doraise=True)
            print_pass(f"{filename} - sintaxis correcta")
        except py_compile.PyCompileError as e:
            print_fail(f"{filename} - error de sintaxis")
            errors.append(f"Syntax error in {filename}: {e}")

    return len(errors) == 0, errors

# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def main():
    """Ejecutar todos los tests"""

    print(f"\n{Colors.BOLD}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{'BOT TURISTICO DE CALI - TEST SUITE'.center(60)}{Colors.END}")
    print(f"{Colors.BOLD}{'='*60}{Colors.END}")

    all_tests = [
        ("Imports y Sintaxis", test_imports),
        ("MCP Orchestrator", test_mcp_orchestrator),
        ("Knowledge Base", test_knowledge_base),
        ("Translations", test_translations),
        ("Environment Variables", test_environment),
        ("Syntax Check", test_syntax)
    ]

    results = []
    all_errors = []

    for test_name, test_func in all_tests:
        try:
            passed, errors = test_func()
            results.append((test_name, passed))
            if errors:
                all_errors.extend(errors)
        except Exception as e:
            print_fail(f"Test {test_name} crashed: {e}")
            results.append((test_name, False))
            all_errors.append(str(e))

    # Summary
    print_header("RESUMEN DE TESTS")

    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)

    for test_name, passed in results:
        status = f"{Colors.GREEN}✓ PASS{Colors.END}" if passed else f"{Colors.RED}✗ FAIL{Colors.END}"
        print(f"  {status}  {test_name}")

    print(f"\n{Colors.BOLD}Total: {passed_count}/{total_count} tests pasaron{Colors.END}")

    if all_errors:
        print(f"\n{Colors.RED}{Colors.BOLD}ERRORES ENCONTRADOS:{Colors.END}")
        for i, error in enumerate(all_errors[:10], 1):  # Max 10 errors
            print(f"{Colors.RED}  {i}. {error}{Colors.END}")

    # Exit code
    if passed_count == total_count:
        print(f"\n{Colors.GREEN}{Colors.BOLD}✓ TODOS LOS TESTS PASARON - LISTO PARA DEPLOY{Colors.END}\n")
        return 0
    else:
        print(f"\n{Colors.RED}{Colors.BOLD}✗ ALGUNOS TESTS FALLARON - NO DEPLOYAR{Colors.END}\n")
        return 1

if __name__ == '__main__':
    sys.exit(main())
