"""
API de Shopping - Información sobre centros comerciales y compras en Cali
Combina datos locales de Cali con Fake Store API para recomendaciones de productos
"""

import httpx
import logging
from typing import Dict, Optional, List

logger = logging.getLogger(__name__)

# URL de Fake Store API (para categorías y productos de referencia)
FAKE_STORE_API = "https://fakestoreapi.com"

# ============================================================================
# CENTROS COMERCIALES Y ZONAS DE COMPRAS EN CALI
# ============================================================================

CENTROS_COMERCIALES_CALI = {
    "unicentro": {
        "nombre": "Unicentro",
        "descripcion": "El centro comercial más grande de Cali con más de 400 tiendas, cine, zona de comidas y entretenimiento.",
        "ubicacion": "Calle 5 con Carrera 100",
        "gps": {"lat": 3.3478, "lon": -76.5292},
        "google_maps": "https://maps.app.goo.gl/unicentro-cali",
        "horario": "Lunes a Sábado: 10am-9pm, Domingo: 11am-8pm",
        "categorias": ["ropa", "tecnología", "hogar", "deportes", "joyería", "juguetes"],
        "tiendas_destacadas": ["Falabella", "Éxito", "Zara", "Apple Store", "Nike Store"],
        "zona_comidas": True,
        "cine": True,
        "parqueadero": "Gratis primeras 2 horas",
        "como_llegar": "MIO estación Unicentro",
        "tips": "Muy concurrido fines de semana. Mejor visitar entre semana."
    },
    "chipichape": {
        "nombre": "Chipichape",
        "descripcion": "Centro comercial premium con tiendas de lujo, restaurantes gourmet y zona de entretenimiento.",
        "ubicacion": "Autopista Simón Bolívar con Calle 38N",
        "gps": {"lat": 3.4625, "lon": -76.5428},
        "google_maps": "https://maps.app.goo.gl/chipichape-cali",
        "horario": "Lunes a Domingo: 10am-9pm",
        "categorias": ["moda", "lujo", "tecnología", "hogar", "belleza"],
        "tiendas_destacadas": ["Grupo Éxito", "Studio F", "Arturo Calle", "Mac Cosmetics"],
        "zona_comidas": True,
        "cine": True,
        "parqueadero": "Gratis primeras 3 horas",
        "como_llegar": "MIO estación Chipichape o taxi",
        "tips": "Excelentes restaurantes. Zona de comidas con vista panorámica."
    },
    "jardin_plaza": {
        "nombre": "Jardín Plaza",
        "descripcion": "Centro comercial familiar con amplia oferta de entretenimiento y compras.",
        "ubicacion": "Carrera 98 con Calle 25",
        "gps": {"lat": 3.3889, "lon": -76.5294},
        "google_maps": "https://maps.app.goo.gl/jardin-plaza-cali",
        "horario": "Lunes a Domingo: 10am-9pm",
        "categorias": ["ropa", "tecnología", "deportes", "infantil", "hogar"],
        "tiendas_destacadas": ["Éxito", "Panamericana", "Adidas", "Totto"],
        "zona_comidas": True,
        "cine": True,
        "parqueadero": "Gratis",
        "como_llegar": "MIO o taxi",
        "tips": "Bueno para familias. Área de juegos para niños."
    },
    "cosmocentro": {
        "nombre": "Cosmocentro",
        "descripcion": "Centro comercial con enfoque en moda y tecnología.",
        "ubicacion": "Calle 5 con Carrera 104",
        "gps": {"lat": 3.3456, "lon": -76.5345},
        "google_maps": "https://maps.app.goo.gl/cosmocentro-cali",
        "horario": "Lunes a Domingo: 10am-9pm",
        "categorias": ["moda", "tecnología", "calzado", "deportes"],
        "tiendas_destacadas": ["Flamingo", "La Riviera", "Springfield"],
        "zona_comidas": True,
        "cine": True,
        "parqueadero": "Gratis",
        "como_llegar": "MIO o taxi",
        "tips": "Buenos precios en tecnología."
    },
    "palmetto_plaza": {
        "nombre": "Palmetto Plaza",
        "descripcion": "Centro comercial al aire libre estilo americano con tiendas ancla y boutiques.",
        "ubicacion": "Autopista Cali-Jamundí Km 1",
        "gps": {"lat": 3.3123, "lon": -76.5189},
        "google_maps": "https://maps.app.goo.gl/palmetto-plaza-cali",
        "horario": "Lunes a Domingo: 10am-9pm",
        "categorias": ["moda", "hogar", "deportes", "mascotas", "decoración"],
        "tiendas_destacadas": ["HomeCenter", "Decathlon", "Corona"],
        "zona_comidas": True,
        "cine": False,
        "parqueadero": "Gratis",
        "como_llegar": "Taxi o carro particular",
        "tips": "Ideal para compras de hogar y decoración."
    }
}

# Categorías de productos típicos que buscan turistas
CATEGORIAS_TURISTAS = {
    "artesanias": {
        "nombre": "Artesanías Colombianas",
        "descripcion": "Productos artesanales hechos a mano por artistas locales",
        "donde_comprar": ["San Antonio", "La Galería", "Loma de la Cruz"],
        "productos": ["mochilas wayuu", "sombreros vueltiaos", "ruanas", "cerámicas", "joyería artesanal"],
        "precio_promedio": "20,000 - 200,000 COP"
    },
    "cafe": {
        "nombre": "Café Colombiano",
        "descripcion": "Café de alta calidad del Valle del Cauca y regiones cafeteras",
        "donde_comprar": ["Unicentro", "Chipichape", "Tiendas especializadas"],
        "productos": ["café en grano", "café molido", "café premium", "accesorios de café"],
        "precio_promedio": "15,000 - 80,000 COP"
    },
    "ropa_tipica": {
        "nombre": "Ropa Típica",
        "descripcion": "Vestimenta tradicional colombiana y ropa de salsa",
        "donde_comprar": ["San Antonio", "Centro de Cali", "Centros comerciales"],
        "productos": ["vestidos de salsa", "guayaberas", "sombreros", "alpargatas"],
        "precio_promedio": "30,000 - 300,000 COP"
    },
    "dulces": {
        "nombre": "Dulces Típicos",
        "descripcion": "Dulces y postres tradicionales del Valle del Cauca",
        "donde_comprar": ["La Galería", "Mercados locales", "Tiendas especializadas"],
        "productos": ["manjar blanco", "arequipe", "cocadas", "brevas", "cholao"],
        "precio_promedio": "5,000 - 30,000 COP"
    }
}


async def obtener_categorias_productos() -> List[str]:
    """
    Obtiene categorías de productos disponibles

    Returns:
        Lista de categorías
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{FAKE_STORE_API}/products/categories")
            response.raise_for_status()
            categorias = response.json()

            logger.info(f"Categorías obtenidas: {categorias}")
            return categorias

    except Exception as e:
        logger.error(f"Error obteniendo categorías: {e}")
        # Fallback a categorías predefinidas
        return ["electronics", "jewelery", "men's clothing", "women's clothing"]


async def obtener_productos_categoria(categoria: str, limit: int = 5) -> Optional[List[Dict]]:
    """
    Obtiene productos de una categoría específica (para referencia de precios)

    Args:
        categoria: Categoría de productos
        limit: Número máximo de productos

    Returns:
        Lista de productos
    """
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{FAKE_STORE_API}/products/category/{categoria}",
                params={'limit': limit}
            )
            response.raise_for_status()
            productos = response.json()

            logger.info(f"Productos obtenidos: {len(productos)} en categoría '{categoria}'")
            return productos

    except Exception as e:
        logger.error(f"Error obteniendo productos: {e}")
        return None


async def generar_contexto_shopping(query: str = '') -> str:
    """
    Genera contexto de shopping para el bot basado en la consulta

    Args:
        query: Consulta del usuario (para personalizar recomendaciones)

    Returns:
        String con información de shopping formateada
    """
    try:
        query_lower = query.lower()

        contexto = "GUÍA DE COMPRAS EN CALI:\n\n"

        # Si pregunta por centros comerciales
        if any(word in query_lower for word in ['centro comercial', 'mall', 'comprar', 'tienda', 'shopping']):
            contexto += "🛍️ PRINCIPALES CENTROS COMERCIALES:\n\n"

            for cc_id, cc in list(CENTROS_COMERCIALES_CALI.items())[:3]:
                contexto += f"📍 {cc['nombre']}\n"
                contexto += f"   {cc['descripcion']}\n"
                contexto += f"   📍 {cc['ubicacion']}\n"
                contexto += f"   ⏰ {cc['horario']}\n"
                contexto += f"   🚌 Cómo llegar: {cc['como_llegar']}\n"
                contexto += f"   💡 Tip: {cc['tips']}\n\n"

        # Si pregunta por artesanías o souvenirs
        if any(word in query_lower for word in ['artesania', 'souvenir', 'recuerdo', 'regalo', 'tipico']):
            contexto += "🎨 ARTESANÍAS Y SOUVENIRS:\n\n"

            for cat_id, cat in CATEGORIAS_TURISTAS.items():
                if cat_id in ['artesanias', 'cafe', 'dulces']:
                    contexto += f"• {cat['nombre']}: {cat['descripcion']}\n"
                    contexto += f"  📍 Dónde: {', '.join(cat['donde_comprar'][:2])}\n"
                    contexto += f"  💰 Precio: {cat['precio_promedio']}\n\n"

        # Si pregunta por ropa o moda
        if any(word in query_lower for word in ['ropa', 'vestido', 'moda', 'clothing', 'fashion']):
            contexto += "👗 ROPA Y MODA:\n\n"
            contexto += "Mejores lugares:\n"
            contexto += "• Unicentro - Mayor variedad de marcas\n"
            contexto += "• Chipichape - Moda premium y tiendas de lujo\n"
            contexto += "• San Antonio - Ropa típica y vestidos de salsa\n\n"

        # Si pregunta por tecnología
        if any(word in query_lower for word in ['tecnologia', 'celular', 'computador', 'electronics', 'phone']):
            contexto += "📱 TECNOLOGÍA:\n\n"
            contexto += "Mejores lugares:\n"
            contexto += "• Unicentro - Apple Store, Samsung, tiendas especializadas\n"
            contexto += "• Chipichape - Tecnología premium\n"
            contexto += "• Cosmocentro - Buenos precios en electrónicos\n\n"

        # Información general si no hay keywords específicas
        if len(contexto) == len("GUÍA DE COMPRAS EN CALI:\n\n"):
            contexto += "🛍️ Top 3 Centros Comerciales:\n\n"
            for cc in ["unicentro", "chipichape", "jardin_plaza"]:
                cc_data = CENTROS_COMERCIALES_CALI[cc]
                contexto += f"📍 {cc_data['nombre']} - {cc_data['descripcion'][:80]}...\n"

            contexto += "\n🎁 Souvenirs Típicos:\n"
            contexto += "• Café colombiano (15,000-80,000 COP)\n"
            contexto += "• Artesanías (20,000-200,000 COP)\n"
            contexto += "• Dulces típicos (5,000-30,000 COP)\n"

        return contexto

    except Exception as e:
        logger.error(f"Error generando contexto shopping: {e}")
        return "Información de shopping no disponible temporalmente."


async def buscar_centro_comercial(nombre: str) -> Optional[Dict]:
    """
    Busca información de un centro comercial específico

    Args:
        nombre: Nombre del centro comercial

    Returns:
        Información del centro comercial o None
    """
    nombre_lower = nombre.lower()

    for cc_id, cc_data in CENTROS_COMERCIALES_CALI.items():
        if nombre_lower in cc_data['nombre'].lower() or nombre_lower in cc_id:
            return cc_data

    return None


async def recomendar_shopping_turista() -> str:
    """
    Genera recomendaciones de shopping específicas para turistas

    Returns:
        String con recomendaciones formateadas
    """
    recomendaciones = """🎁 RECOMENDACIONES DE COMPRAS PARA TURISTAS:

🛍️ Imprescindibles para llevar:
1. ☕ Café colombiano del Valle del Cauca
   Dónde: Unicentro, Chipichape, tiendas especializadas
   Precio: 15,000-80,000 COP

2. 🎨 Artesanías locales
   Dónde: Barrio San Antonio, La Galería
   Precio: 20,000-200,000 COP

3. 🍬 Dulces típicos (manjar blanco, arequipe, cocadas)
   Dónde: La Galería, mercados locales
   Precio: 5,000-30,000 COP

📍 Mejores lugares para comprar:
• Unicentro - Lo más completo (400+ tiendas)
• San Antonio - Artesanías y souvenirs únicos
• La Galería - Productos locales auténticos
• Chipichape - Compras premium

💡 Tips:
• Muchos centros comerciales aceptan tarjetas internacionales
• IVA: 19% incluido en precios
• Regateo común en mercados artesanales, no en centros comerciales
• Horarios típicos: 10am-9pm todos los días
"""

    return recomendaciones


# Función de prueba
async def main():
    """Función de prueba"""
    print("🛍️ Probando Shopping API\n")

    print("1. Centros comerciales:")
    contexto_general = await generar_contexto_shopping('centro comercial')
    print(contexto_general[:300] + "...\n")

    print("2. Búsqueda específica (Unicentro):")
    unicentro = await buscar_centro_comercial('unicentro')
    if unicentro:
        print(f"   {unicentro['nombre']}: {unicentro['descripcion']}\n")

    print("3. Recomendaciones para turistas:")
    recomendaciones = await recomendar_shopping_turista()
    print(recomendaciones[:200] + "...\n")

    print("4. Categorías de Fake Store API:")
    categorias = await obtener_categorias_productos()
    print(f"   Categorías: {categorias}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
