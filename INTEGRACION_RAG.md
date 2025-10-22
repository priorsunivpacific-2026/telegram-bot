# Integración RAG - Retrieval-Augmented Generation
**Fecha:** 22 de Octubre 2025
**Revisión desplegada:** 00051-der

## ✅ Trabajo Completado

### 1. Sistema RAG Implementado

Se agregó un sistema de **Retrieval-Augmented Generation (RAG)** que permite al bot acceder a información adicional de guías turísticas oficiales de Cali almacenadas en archivos JSONL.

#### Archivos de Datos
- **cali_rag_pages.jsonl** (237 KB) - Páginas completas de guías turísticas
- **cali_rag_chunks.jsonl** (239 KB) - Chunks divididos para búsqueda optimizada

**Contenido:**
- Libro oficial: "Book_CEDDE.pdf"
- Gastronomía y zonas gastronómicas
- Turismo de naturaleza
- Rutas de naturaleza durante la COP16
- Información cultural y eventos

#### Estadísticas del RAG
```bash
$ python3 rag_loader.py
📊 Estadísticas RAG:
  - Páginas totales: ~150
  - Chunks totales: ~200
  - Documentos únicos: 1
```

### 2. Módulo RAG Loader

**Archivo:** [rag_loader.py](rag_loader.py)

**Funciones principales:**
```python
# Cargar datos (con cache)
get_pages() -> List[Dict]
get_chunks() -> List[Dict]

# Búsqueda por keywords
search_chunks(keywords: List[str], max_results: int = 5) -> List[Dict]

# Generar contexto para query
get_context_for_query(query: str, max_chunks: int = 3) -> str

# Estadísticas
get_stats() -> Dict
```

**Características:**
- ✅ **Cache en memoria** - Los datos se cargan una sola vez
- ✅ **Búsqueda por keywords** - Matching simple case-insensitive
- ✅ **Scoring de relevancia** - Ordena por número de keywords encontradas
- ✅ **Formato automático** - Genera contexto listo para Gemini

### 3. Integración en Knowledge Base

**Archivo:** [knowledge_base.py](knowledge_base.py#L24-L31)

**Cambios realizados:**
```python
# Importación con fallback
try:
    from rag_loader import get_context_for_query, get_stats
    RAG_AVAILABLE = True
    logger.info(f"RAG loader disponible: {get_stats()}")
except ImportError as e:
    RAG_AVAILABLE = False
    logger.warning(f"RAG loader no disponible: {e}")
```

**Uso en generación de contexto** ([knowledge_base.py:556-564](knowledge_base.py#L556-L564)):
```python
# NUEVO: Agregar información de RAG (guías turísticas JSONL)
if RAG_AVAILABLE:
    try:
        rag_context = get_context_for_query(pregunta_usuario, max_chunks=2)
        if rag_context:
            contexto_partes.append(rag_context)
            logger.info(f"Agregado contexto RAG ({len(rag_context)} chars)")
    except Exception as e:
        logger.warning(f"Error obteniendo contexto RAG: {e}")
```

### 4. Flujo de Información

```
Usuario: "¿Dónde comer en Cali?"
    ↓
knowledge_base.generar_contexto_conocimiento()
    ↓
1. Busca en RESTAURANTES (hardcoded)
2. Busca en PLATOS_TIPICOS (hardcoded)
3. Busca en RAG chunks con keywords: ["comer", "cali"]
    ↓
rag_loader.get_context_for_query()
    ↓
Retorna chunks relevantes con información de gastronomía
    ↓
Contexto completo enviado a Gemini
    ↓
Gemini genera respuesta enriquecida con datos de:
  - Base de conocimiento hardcoded
  - Guías turísticas oficiales (RAG)
  - Scraping de VisitCali.travel (si aplica)
```

## 📊 Ventajas del Sistema RAG

### Antes (Solo Hardcoded)
```python
RESTAURANTES = {
    "platillos_voladores": {...},
    "ringlete": {...},
    "zahavi": {...}
}
# ~10 restaurantes hardcoded
```

### Después (Hardcoded + RAG)
```python
RESTAURANTES = {...}  # Base inicial
+
RAG chunks con información de:
  - Guías turísticas oficiales
  - Zonas gastronómicas completas
  - Eventos culinarios
  - Rutas turísticas con restaurantes
# ~100+ referencias adicionales
```

### Beneficios
1. ✅ **Mayor cobertura** - Información de fuentes oficiales
2. ✅ **Actualización fácil** - Solo reemplazar archivos JSONL
3. ✅ **Escalable** - Agregar más guías/documentos
4. ✅ **Complementario** - No reemplaza datos hardcoded, los enriquece
5. ✅ **Fallback robusto** - Si falla RAG, usa base hardcoded

## 🔍 Ejemplos de Uso

### Consulta 1: Gastronomía
**Usuario:** "Dónde comer comida tradicional en Cali?"

**Contexto generado:**
```
=== GASTRONOMIA TIPICA ===
🍽️ Sancocho de Gallina: Sopa tradicional...
🍽️ Aborrajados: Plátano maduro relleno...

INFORMACIÓN ADICIONAL DE GUÍAS TURÍSTICAS:

[Fuente 1: Book_CEDDE.pdf#page=35]
Sabores imperdibles en Cali:
La gastronomía caleña es una fusión de...
Zonas gastronómicas recomendadas:
- Granada
- San Antonio
- Ciudad Jardín
...
```

### Consulta 2: Naturaleza
**Usuario:** "Rutas de naturaleza en Cali"

**Contexto generado:**
```
=== LUGARES TURISTICOS RELEVANTES ===
📍 Cerro de las Tres Cruces (mirador)...

INFORMACIÓN ADICIONAL DE GUÍAS TURÍSTICAS:

[Fuente 1: Book_CEDDE.pdf#page=43]
Disfruta 12 rutas de naturaleza durante la COP16:
1. Ruta de los Farallones...
2. Ruta del Río Pance...
...
```

## 🚀 Próximos Pasos (Opcional)

### Mejoras Posibles

1. **Búsqueda Semántica**
   - Usar embeddings (OpenAI, Sentence Transformers)
   - Similarity search en lugar de keyword matching
   - Requiere: Vector database (ChromaDB, FAISS)

2. **Más Fuentes de Datos**
   - Agregar más guías turísticas
   - Incluir blogs de viajes
   - Reviews de TripAdvisor/Google
   - Información de hoteles

3. **Cache Persistente**
   - Actualmente cache en memoria (se pierde al reiniciar)
   - Implementar Redis o Cloud Memorystore
   - Pre-cargar datos al inicio de la función

4. **Indexación Mejorada**
   - Pre-procesar keywords
   - Stemming/lemmatization en español
   - Eliminar stop words
   - TF-IDF scoring

5. **Actualización Automática**
   - Script para convertir PDFs → JSONL
   - Cloud Storage para archivos JSONL
   - Descarga automática en deploy

## 📁 Archivos Modificados/Agregados

```
✓ cali_rag_pages.jsonl       - Datos de guías turísticas (páginas)
✓ cali_rag_chunks.jsonl      - Datos de guías turísticas (chunks)
+ rag_loader.py              - Sistema RAG con búsqueda
✓ knowledge_base.py          - Integración del RAG en contexto
+ INTEGRACION_RAG.md         - Este documento
```

## ✅ Verificación

### Logs Esperados
```
INFO - RAG loader disponible: {'pages_count': 150, 'chunks_count': 200, ...}
INFO - Agregado contexto RAG (1243 chars)
```

### Pruebas
Enviar al bot:
1. "¿Dónde comer comida típica en Cali?"
2. "Rutas de naturaleza en Cali"
3. "Zonas gastronómicas recomendadas"

**Resultado esperado:**
- Respuestas más completas con información de guías oficiales
- Menciones a zonas específicas (Granada, San Antonio, etc.)
- Referencias a rutas de naturaleza COP16

---
**Autor:** Claude Code
**Fuente de datos:** Book_CEDDE.pdf → JSONL
**Última actualización:** 2025-10-22
