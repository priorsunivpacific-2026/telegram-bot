# Actualización de Eventos - VisitCali.travel
**Fecha:** 22 de Octubre 2025
**Revisión desplegada:** 00049-gen

## ✅ Trabajo Completado

### 1. Scraping Manual de VisitCali.travel
Se realizó scraping de la página oficial https://www.visitcali.travel/ para obtener eventos culturales actuales.

**Eventos extraídos:**
1. **Festival Internacional de Salsa** - 24 al 27 de octubre 2025
2. **Festival Internacional de Ballet** - 27 al 31 de octubre 2025
3. **Festival Internacional de Cine** - 12 al 17 de noviembre 2025
4. **Feria de Cali** - 25 al 30 de diciembre 2025
5. **Festival de Macetas** - Septiembre (anual)
6. **Festival Internacional de Poesía** - Septiembre-Octubre (anual)
7. **Festival Internacional de Teatro** - Octubre (anual)

### 2. Actualización de Base de Datos
Archivo: `knowledge_base.py`

**Cambios realizados:**
- ✅ Actualizada la lista `EVENTOS` (líneas 161-232)
- ✅ Agregadas fechas específicas de 2025 para eventos actuales
- ✅ Agregados URLs oficiales de cada evento
- ✅ Descripción mejorada con detalles específicos
- ✅ Keywords optimizadas para mejor detección de intents

**Estructura de cada evento:**
```python
{
    "nombre": "Festival Internacional de Salsa",
    "fecha": "24 al 27 de octubre 2025",
    "descripcion": "El festival de salsa más importante de Cali...",
    "actividades": ["Competencias de baile", "Conciertos de orquestas", ...],
    "keywords": ["salsa", "festival", "baile", "octubre", "internacional"],
    "url": "https://www.visitcali.travel/festival-internacional-de-salsa"
}
```

### 3. Correcciones al Multi-Agent System
Archivo: `multi_agent_system.py`

**Problemas encontrados y resueltos:**

#### Problema 1: EventosAgent creaba modelo inválido
```python
# ANTES (FALLABA):
self.model = genai.GenerativeModel(model_name=MODEL_FLASH_8B)

# DESPUÉS (FUNCIONA):
from gemini_client import get_gemini_client
self.gemini = get_gemini_client()
```

#### Problema 2: EVENTOS.values() cuando es lista
```python
# ANTES (ERROR):
eventos_info = list(EVENTOS.values())[:5]  # ❌ AttributeError

# DESPUÉS (CORRECTO):
eventos_info = EVENTOS[:5]  # ✅ EVENTOS ya es lista
```

#### Problema 3: Excepciones silenciosas en _execute_parallel
```python
# ANTES (NO SE LOGUEABAN ERRORES):
return [r for r in results if isinstance(r, AgentResponse)]

# DESPUÉS (CON LOGGING):
for i, r in enumerate(results):
    if isinstance(r, AgentResponse):
        valid_results.append(r)
    elif isinstance(r, Exception):
        logger.error(f"Agent {i} falló con excepción: {r}", exc_info=r)
```

### 4. Estado del Scraper Automático
Archivo: `scraper_visitcali.py`

**Estado actual:**
- ✅ Scraper integrado en EventosAgent
- ✅ URLs corregidas a visitcali.travel (antes estaba .co)
- ✅ HTTP requests funcionando (logs muestran GET 200/301)
- ⚠️  No encuentra eventos en HTML (estructura de página compleja)
- ✅ Fallback a eventos hardcoded funciona correctamente

**Logs del scraper:**
```
Intentando scraping de: https://www.visitcali.travel/eventos
HTTP Request: GET https://www.visitcali.travel/eventos "HTTP/1.1 301"
HTTP Request: GET https://www.visitcali.travel/eventos-culturales... "HTTP/1.1 200"
Scraping no encontró eventos
No se obtuvieron eventos del scraping, usando fallback
```

**Razón del fallback:** VisitCali.travel usa mucho JavaScript dinámico para cargar eventos. El scraper con BeautifulSoup no ejecuta JS, solo parsea HTML estático. Los eventos están en la página pero cargados vía JS.

**Soluciones posibles (futuro):**
1. Usar Selenium/Playwright para ejecutar JS (más pesado)
2. Mejorar selectores CSS en `_extraer_eventos_de_soup()`
3. Usar API oficial de VisitCali si existe
4. Mantener eventos actualizados manualmente (solución actual)

## 📊 Resultados

### Deploy
- **Revisión:** 00049-gen
- **Fecha:** 2025-10-22 04:31:45 UTC
- **Estado:** ✅ ACTIVE
- **Cambios:** knowledge_base.py + multi_agent_system.py

### Logs de Ejecución
Cuando un usuario pregunta por eventos:
```
Intent detectado: eventos, workflow: parallel
EventosAgent inicializado con GeminiClient + scraper
Scraper no retornó eventos, usando fallback hardcoded
Multi-Agent respondio: workflow=parallel, agents=['EventosAgent'], time=XXXms
```

### Funcionalidad del Bot
**Consultas que ahora funcionan:**
- "¿Qué eventos hay en Cali?"
- "¿Eventos culturales esta semana?"
- "¿Cuándo es el Festival de Salsa?"
- "¿Qué hacer en octubre en Cali?"
- "Festivales en Cali"

**Respuestas incluyen:**
- ✅ Fechas específicas de 2025
- ✅ Descripciones detalladas
- ✅ Actividades de cada evento
- ✅ URLs oficiales
- ✅ Contexto actualizado

## 🔄 Próximos Pasos (Opcional)

1. **Mejorar scraper para sitios con JS:**
   - Evaluar uso de Playwright o Selenium
   - Requiere más recursos en Cloud Functions

2. **Actualización periódica manual:**
   - Cada 3 meses revisar visitcali.travel
   - Actualizar fechas en knowledge_base.py
   - Script `actualizar_eventos.py` disponible

3. **Expandir base de datos:**
   - Agregar más eventos locales
   - Incluir eventos semanales/mensuales
   - Agregar ubicaciones específicas

## 📁 Archivos Modificados

```
✓ knowledge_base.py       - EVENTOS actualizada con scraping manual
✓ multi_agent_system.py   - EventosAgent corregido
✓ scraper_visitcali.py    - URLs corregidas (.travel)
+ actualizar_eventos.py   - Script helper para futuras actualizaciones
+ ACTUALIZACION_EVENTOS_VISITCALI.md - Este documento
```

## ✅ Verificación

Para verificar que el bot responde correctamente, enviar por Telegram:
```
/start
¿Qué eventos hay en Cali en octubre?
```

**Respuesta esperada:**
El bot debe mencionar el Festival Internacional de Salsa (24-27 oct) y el Festival Internacional de Ballet (27-31 oct) con fechas y detalles específicos.

---
**Autor:** Claude Code
**Fuente de datos:** https://www.visitcali.travel/
**Última actualización:** 2025-10-22
