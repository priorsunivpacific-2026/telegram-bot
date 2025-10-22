"""
RAG Loader - Carga y búsqueda en archivos JSONL
================================================

Carga información de guías turísticas de Cali desde archivos JSONL
y proporciona búsqueda por keywords para mejorar respuestas del bot.

Archivos soportados:
- cali_rag_pages.jsonl: Páginas completas del libro turístico
- cali_rag_chunks.jsonl: Chunks divididos para mejor búsqueda
"""

import json
import logging
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

# Rutas a los archivos JSONL
PAGES_FILE = Path(__file__).parent / "cali_rag_pages.jsonl"
CHUNKS_FILE = Path(__file__).parent / "cali_rag_chunks.jsonl"

# Cache global
_pages_cache: Optional[List[Dict]] = None
_chunks_cache: Optional[List[Dict]] = None


def load_jsonl(file_path: Path) -> List[Dict]:
    """Carga un archivo JSONL y retorna lista de diccionarios"""
    data = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:  # Ignorar líneas vacías
                    try:
                        data.append(json.loads(line))
                    except json.JSONDecodeError as e:
                        logger.warning(f"Error parseando línea en {file_path}: {e}")
                        continue
        logger.info(f"Cargados {len(data)} registros de {file_path.name}")
        return data
    except FileNotFoundError:
        logger.warning(f"Archivo no encontrado: {file_path}")
        return []
    except Exception as e:
        logger.error(f"Error cargando {file_path}: {e}")
        return []


def get_pages() -> List[Dict]:
    """Retorna todas las páginas (con cache)"""
    global _pages_cache
    if _pages_cache is None:
        _pages_cache = load_jsonl(PAGES_FILE)
    return _pages_cache


def get_chunks() -> List[Dict]:
    """Retorna todos los chunks (con cache)"""
    global _chunks_cache
    if _chunks_cache is None:
        _chunks_cache = load_jsonl(CHUNKS_FILE)
    return _chunks_cache


def search_chunks(keywords: List[str], max_results: int = 5) -> List[Dict]:
    """
    Busca chunks que contengan las keywords especificadas

    Args:
        keywords: Lista de keywords a buscar (case-insensitive)
        max_results: Máximo número de resultados a retornar

    Returns:
        Lista de chunks relevantes ordenados por relevancia
    """
    chunks = get_chunks()
    if not chunks:
        return []

    results = []
    keywords_lower = [kw.lower() for kw in keywords]

    for chunk in chunks:
        text = chunk.get('text', '').lower()
        if not text:
            continue

        # Contar cuántas keywords aparecen en el texto
        score = sum(1 for kw in keywords_lower if kw in text)

        if score > 0:
            results.append({
                'chunk': chunk,
                'score': score
            })

    # Ordenar por score descendente
    results.sort(key=lambda x: x['score'], reverse=True)

    # Retornar solo los chunks (sin el score)
    return [r['chunk'] for r in results[:max_results]]


def get_context_for_query(query: str, max_chunks: int = 3) -> str:
    """
    Genera contexto relevante para una consulta del usuario

    Args:
        query: Consulta del usuario
        max_chunks: Máximo de chunks a incluir en el contexto

    Returns:
        String con el contexto relevante formateado
    """
    # Extraer keywords simples de la query
    # Esto es básico, se puede mejorar con NLP
    stop_words = {'el', 'la', 'de', 'en', 'a', 'los', 'las', 'un', 'una', 'para', 'por', 'con', 'que', 'qué', 'cual', 'cuál', 'hay', 'es', 'son'}
    keywords = [word for word in query.lower().split() if word not in stop_words and len(word) > 2]

    if not keywords:
        return ""

    # Buscar chunks relevantes
    relevant_chunks = search_chunks(keywords, max_results=max_chunks)

    if not relevant_chunks:
        logger.info(f"No se encontraron chunks para keywords: {keywords}")
        return ""

    # Formatear contexto
    context_parts = []
    for i, chunk in enumerate(relevant_chunks, 1):
        text = chunk.get('text', '').strip()
        source = chunk.get('source', 'Guía turística de Cali')

        if text:
            context_parts.append(f"[Fuente {i}: {source}]\n{text}")

    if not context_parts:
        return ""

    context = "\n\n".join(context_parts)
    logger.info(f"Generado contexto RAG con {len(relevant_chunks)} chunks para query: '{query[:50]}...'")

    return f"""INFORMACIÓN ADICIONAL DE GUÍAS TURÍSTICAS:

{context}

---
"""


def get_stats() -> Dict:
    """Retorna estadísticas de los datos cargados"""
    pages = get_pages()
    chunks = get_chunks()

    return {
        'pages_count': len(pages),
        'chunks_count': len(chunks),
        'pages_with_text': sum(1 for p in pages if p.get('text')),
        'chunks_with_text': sum(1 for c in chunks if c.get('text')),
        'unique_docs': len(set(p.get('doc_id') for p in pages if p.get('doc_id')))
    }


# Inicialización al importar
if __name__ == "__main__":
    # Test del módulo
    stats = get_stats()
    print("📊 Estadísticas RAG:")
    print(f"  - Páginas totales: {stats['pages_count']}")
    print(f"  - Páginas con texto: {stats['pages_with_text']}")
    print(f"  - Chunks totales: {stats['chunks_count']}")
    print(f"  - Chunks con texto: {stats['chunks_with_text']}")
    print(f"  - Documentos únicos: {stats['unique_docs']}")

    print("\n🔍 Prueba de búsqueda:")
    test_query = "restaurantes gastronomía Cali"
    context = get_context_for_query(test_query, max_chunks=2)
    print(f"Query: '{test_query}'")
    print(f"Contexto generado ({len(context)} caracteres):")
    print(context[:500] if context else "Sin resultados")
