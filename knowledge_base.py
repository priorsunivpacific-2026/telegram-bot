"""
Base de Conocimiento - Lugares Turisticos de Santiago de Cali
==============================================================

Este modulo contiene informacion estructurada sobre lugares turisticos,
eventos, gastronomia y datos culturales de Cali.

FASE 3.1: Knowledge Base inicial con datos hardcoded
FASE 3.2: Scraping de VisitCali.travel para eventos en tiempo real

ESTRUCTURA:
- LUGARES_TURISTICOS: dict con lugares iconicos de Cali
- EVENTOS: lista de eventos culturales importantes (fallback)
- RESTAURANTES: recomendaciones gastronomicas
- CONSEJOS: tips practicos para turistas
"""

import logging
from scraper_visitcali import obtener_contexto_eventos
import asyncio

logger = logging.getLogger(__name__)

# Importar RAG loader para información adicional de guías turísticas
try:
    from rag_loader import get_context_for_query, get_stats
    RAG_AVAILABLE = True
    logger.info(f"RAG loader disponible: {get_stats()}")
except ImportError as e:
    RAG_AVAILABLE = False
    logger.warning(f"RAG loader no disponible: {e}")

# Importar APIs de clima y tráfico
try:
    from weather_api import generar_contexto_clima
    WEATHER_API_AVAILABLE = True
    logger.info("Weather API disponible")
except ImportError as e:
    WEATHER_API_AVAILABLE = False
    logger.warning(f"Weather API no disponible: {e}")

try:
    from traffic_api import generar_contexto_trafico
    TRAFFIC_API_AVAILABLE = True
    logger.info("Traffic API disponible")
except ImportError as e:
    TRAFFIC_API_AVAILABLE = False
    logger.warning(f"Traffic API no disponible: {e}")

# ============================================================================
# LUGARES TURISTICOS DE CALI
# ============================================================================

LUGARES_TURISTICOS = {
    "cristo_rey": {
        "nombre": "Cristo Rey",
        "categoria": "monumento",
        "descripcion": "Monumento religioso icónico de Cali, ubicado en el cerro Los Cristales. Ofrece una vista panorámica espectacular de toda la ciudad.",
        "ubicacion": "Cerro Los Cristales, Oeste de Cali",
        "gps": {"lat": 3.4406, "lon": -76.5567},
        "google_maps": "https://maps.app.goo.gl/QzM8xYxR7vY9kZcA8",
        "horario": "Abierto todo el día",
        "costo": "Gratis",
        "como_llegar": "En carro particular o taxi. No se recomienda transporte público por seguridad.",
        "tips": "Visitar al atardecer para mejores fotos. Ir en grupo por seguridad.",
        "keywords": ["cristo", "rey", "monumento", "vista", "panoramica", "cerro"]
    },

    "gato_de_tejada": {
        "nombre": "Gato de Tejada",
        "categoria": "arte_publico",
        "descripcion": "Escultura emblemática de Cali creada por Hernando Tejada. Es un símbolo de la ciudad y punto de encuentro popular.",
        "ubicacion": "Av. 4N con Calle 5, Parque del Gato",
        "gps": {"lat": 3.4516, "lon": -76.5319},
        "google_maps": "https://maps.app.goo.gl/QBvKzX9J3rY7kZcA9",
        "horario": "Espacio público abierto 24/7",
        "costo": "Gratis",
        "como_llegar": "Fácil acceso en MIO (transporte público), estación más cercana: Calima",
        "tips": "Hay muchos gatos decorados por artistas alrededor del parque. Ideal para fotos.",
        "keywords": ["gato", "tejada", "escultura", "arte", "simbolo", "parque"]
    },

    "boulevard_rio_cali": {
        "nombre": "Boulevard del Río Cali",
        "categoria": "espacio_publico",
        "descripcion": "Paseo peatonal renovado a lo largo del río Cali. Perfecto para caminar, hacer ejercicio y disfrutar de la naturaleza en pleno centro.",
        "ubicacion": "A lo largo del Río Cali, desde Calle 25 hasta Calle 15",
        "gps": {"lat": 3.4372, "lon": -76.5225},
        "google_maps": "https://maps.app.goo.gl/XzY9kZcA8QBvKzX9J",
        "horario": "Abierto 24/7, más seguro durante el día",
        "costo": "Gratis",
        "como_llegar": "Múltiples accesos desde el centro de Cali",
        "tips": "Ideal para trotar en la mañana o caminar al atardecer. Hay ciclovía los domingos.",
        "keywords": ["rio", "cali", "boulevard", "paseo", "naturaleza", "centro"]
    },

    "san_antonio": {
        "nombre": "Barrio San Antonio",
        "categoria": "barrio_historico",
        "descripcion": "Barrio bohemio y colonial de Cali. Famoso por sus casas coloridas, iglesia colonial, restaurantes y vida nocturna.",
        "ubicacion": "Colina de San Antonio, Sur-oeste del centro",
        "gps": {"lat": 3.4304, "lon": -76.5387},
        "google_maps": "https://maps.app.goo.gl/vY9kZcA8QBvKzX9J3",
        "horario": "Abierto siempre. Vida nocturna activa jueves-sábado",
        "costo": "Gratis caminar por el barrio",
        "como_llegar": "Taxi o carro particular. Cuesta arriba desde el centro.",
        "tips": "Visitar la Iglesia de San Antonio (1747). Muchos bares y restaurantes con música en vivo.",
        "keywords": ["san", "antonio", "colonial", "iglesia", "bohemio", "bares", "restaurantes"]
    },

    "la_ermita": {
        "nombre": "Iglesia La Ermita",
        "categoria": "iglesia",
        "descripcion": "Iglesia neogótica icónica de Cali, frente al río. Una de las postales más reconocidas de la ciudad.",
        "ubicacion": "Carrera 1 con Calle 13, junto al Puente Ortiz",
        "gps": {"lat": 3.4373, "lon": -76.5361},
        "google_maps": "https://maps.app.goo.gl/8QBvKzX9J3rY7kZcA",
        "horario": "Lunes a Sábado: 7am-12pm y 4pm-7pm. Domingos: misas frecuentes",
        "costo": "Gratis",
        "como_llegar": "En el centro de Cali, fácil acceso en MIO o caminando",
        "tips": "Mejores fotos desde el Puente Ortiz al atardecer. Arquitectura neogótica única en Colombia.",
        "keywords": ["ermita", "iglesia", "neogotica", "rio", "centro", "postal"]
    },

    "zoologico": {
        "nombre": "Zoológico de Cali",
        "categoria": "zoologico",
        "descripcion": "Uno de los mejores zoológicos de América Latina. Hogar de más de 2,500 animales de 800 especies.",
        "ubicacion": "Carrera 2A Oeste, Calle 14, Santa Teresita",
        "gps": {"lat": 3.4447, "lon": -76.5542},
        "google_maps": "https://maps.app.goo.gl/KzX9J3rY7kZcA8QBv",
        "horario": "Martes a Domingo: 9am-4:30pm. Cerrado lunes",
        "costo": "Adultos: ~$20,000 COP, Niños: ~$15,000 COP",
        "como_llegar": "MIO estación Meléndez, luego 10 min caminando",
        "tips": "Llegar temprano para ver animales más activos. Llevar protector solar y agua.",
        "keywords": ["zoologico", "animales", "especies", "familia", "naturaleza"]
    },

    "museo_la_tertulia": {
        "nombre": "Museo La Tertulia",
        "categoria": "museo",
        "descripcion": "Principal museo de arte moderno y contemporáneo de Cali. Incluye sala de cine arte.",
        "ubicacion": "Av. Colombia #5-105 Oeste",
        "gps": {"lat": 3.4428, "lon": -76.5469},
        "google_maps": "https://maps.app.goo.gl/X9J3rY7kZcA8QBvKz",
        "horario": "Martes a Sábado: 10am-6pm, Domingo: 2pm-6pm. Cerrado lunes",
        "costo": "Adultos: ~$8,000 COP, Descuentos para estudiantes",
        "como_llegar": "Cerca del Boulevard del Río, acceso fácil en taxi o MIO",
        "tips": "Exposiciones temporales de artistas colombianos e internacionales. Cafetería agradable.",
        "keywords": ["museo", "arte", "moderno", "contemporaneo", "cultura", "exposiciones"]
    },

    "tres_cruces": {
        "nombre": "Cerro de las Tres Cruces",
        "categoria": "mirador",
        "descripcion": "Mirador natural con las tres cruces icónicas de Cali. Vista de 360° de la ciudad y el valle del Cauca.",
        "ubicacion": "Occidente de Cali, acceso desde Belalcázar",
        "gps": {"lat": 3.4275, "lon": -76.5589},
        "google_maps": "https://maps.app.goo.gl/J3rY7kZcA8QBvKzX9",
        "horario": "Recomendado de día por seguridad (6am-5pm)",
        "costo": "Gratis",
        "como_llegar": "Carro o taxi hasta el parqueadero, luego 20-30 min de caminata",
        "tips": "Ir en grupo. Llevar agua. Increíble para hacer ejercicio y ver el amanecer.",
        "keywords": ["tres", "cruces", "mirador", "vista", "caminata", "ejercicio"]
    },

    "sebastián_de_belalcazar": {
        "nombre": "Monumento a Sebastián de Belalcázar",
        "categoria": "monumento",
        "descripcion": "Estatua ecuestre del fundador de Cali, ubicada en un mirador con vista panorámica de la ciudad.",
        "ubicacion": "Cerro de Belalcázar, Oeste de Cali",
        "gps": {"lat": 3.4292, "lon": -76.5576},
        "google_maps": "https://maps.app.goo.gl/rY7kZcA8QBvKzX9J3",
        "horario": "Abierto todo el día, más seguro durante el día",
        "costo": "Gratis",
        "como_llegar": "Taxi o carro particular. Cerca del inicio de subida a Tres Cruces",
        "tips": "Combinar visita con Tres Cruces. Vista espectacular del valle.",
        "keywords": ["belalcazar", "fundador", "estatua", "mirador", "historia"]
    }
}


# ============================================================================
# EVENTOS Y FESTIVALES
# ============================================================================

EVENTOS = [
    # ===== EVENTOS ACTUALIZADOS DE VISITCALI.TRAVEL (Oct 2025) =====
    {
        "nombre": "Festival Internacional de Salsa",
        "fecha": "24 al 27 de octubre 2025",
        "descripcion": "El festival de salsa más importante de Cali. Competencias internacionales, shows de orquestas, clases magistrales y presentaciones de bailarines de todo el mundo.",
        "actividades": ["Competencias de baile", "Conciertos de orquestas", "Clases de salsa", "Shows internacionales"],
        "keywords": ["salsa", "festival", "baile", "octubre", "internacional"],
        "url": "https://www.visitcali.travel/festival-internacional-de-salsa"
    },
    {
        "nombre": "Festival Internacional de Ballet",
        "fecha": "27 al 31 de octubre 2025",
        "descripcion": "Festival de ballet con presentaciones de compañías nacionales e internacionales. Espectáculos de alta calidad en los principales teatros de Cali.",
        "actividades": ["Presentaciones de ballet", "Compañías internacionales", "Galas especiales", "Talleres"],
        "keywords": ["ballet", "danza", "octubre", "festival", "teatro"],
        "url": "https://www.visitcali.travel/festival-internacional-de-ballet"
    },
    {
        "nombre": "Festival Internacional de Cine de Cali",
        "fecha": "12 al 17 de noviembre 2025",
        "descripcion": "Uno de los festivales de cine más antiguos de América Latina. Proyecciones de cine latinoamericano, europeo y mundial. Premiaciones y encuentros con cineastas.",
        "actividades": ["Proyecciones", "Premiaciones", "Encuentros con directores", "Conferencias de cine"],
        "keywords": ["cine", "festival", "noviembre", "peliculas", "cultura"],
        "url": "https://www.visitcali.travel/festival-internacional-de-cine"
    },
    {
        "nombre": "Feria de Cali",
        "fecha": "25 al 30 de diciembre 2025",
        "descripcion": "La feria más importante de Cali. Incluye desfiles de cabalgata, orquestas de salsa, shows culturales y el famoso Salsódromo. ¡La fiesta más grande del año!",
        "actividades": ["Conciertos de salsa", "Cabalgata", "Salsódromo", "Corridas de toros", "Ferias gastronómicas"],
        "keywords": ["feria", "cali", "diciembre", "salsa", "cabalgata", "salsodromo"],
        "url": "https://www.visitcali.travel/feria-de-cali"
    },
    {
        "nombre": "Festival de Macetas",
        "fecha": "Septiembre (anual)",
        "descripcion": "Festival tradicional de Cali donde se exhiben hermosas macetas y plantas ornamentales. Incluye concursos, venta de plantas y actividades culturales.",
        "actividades": ["Exhibición de macetas", "Concursos", "Venta de plantas", "Cultura caleña"],
        "keywords": ["macetas", "plantas", "septiembre", "tradicion", "cultura"],
        "url": "https://www.visitcali.travel/festival-de-macetas"
    },
    {
        "nombre": "Festival Internacional de Poesía",
        "fecha": "Septiembre-Octubre (anual)",
        "descripcion": "Festival que reúne a poetas de Colombia y el mundo. Lecturas, recitales, talleres y homenajes a grandes poetas.",
        "actividades": ["Recitales de poesía", "Talleres literarios", "Homenajes", "Encuentros con poetas"],
        "keywords": ["poesia", "literatura", "cultura", "festival", "internacional"],
        "url": "https://www.visitcali.travel/festival-internacional-de-poesia"
    },
    {
        "nombre": "Festival Internacional de Teatro",
        "fecha": "Octubre (anual)",
        "descripcion": "Festival de teatro con compañías nacionales e internacionales. Obras de diversos géneros en teatros y espacios públicos de Cali.",
        "actividades": ["Obras de teatro", "Compañías internacionales", "Teatro callejero", "Talleres"],
        "keywords": ["teatro", "obra", "actuacion", "cultura", "internacional"],
        "url": "https://www.visitcali.travel/festival-internacional-de-teatro"
    },
    {
        "nombre": "Festival Petronio Álvarez",
        "fecha": "Agosto (anual)",
        "descripcion": "Festival de música del Pacífico colombiano. Celebra la cultura afrocolombiana con marimba, currulao y chirimía.",
        "actividades": ["Conciertos de música pacífica", "Gastronomía", "Artesanías", "Concursos musicales"],
        "keywords": ["petronio", "alvarez", "pacifico", "afrocolombiano", "musica", "cultura"]
    },
    {
        "nombre": "Encuentro de Melómanos y Coleccionistas",
        "fecha": "Noviembre (anual)",
        "descripcion": "Reunión de amantes de la salsa y coleccionistas de música. Incluye conferencias, intercambio de discos y bailoteca.",
        "actividades": ["Intercambio de vinilos", "Charlas sobre salsa", "Baile", "Exposiciones"],
        "keywords": ["melomanos", "coleccionistas", "salsa", "musica", "vinilos"]
    },
    {
        "nombre": "Salsotecas y Vida Nocturna - Fines de Semana",
        "fecha": "Jueves a Sábado (semanal)",
        "descripcion": "Cali tiene vida nocturna de salsa todos los fines de semana. Lugares como Zaperoco, Topa Tolondra, Tin Tin Deo y más ofrecen música en vivo.",
        "actividades": ["Salsa en vivo", "Shows de baile", "DJ de salsa", "Escuelas de baile"],
        "keywords": ["salsa", "bailar", "discoteca", "noche", "fin de semana"]
    },
    {
        "nombre": "Mercado de Pulgas de San Antonio - Domingos",
        "fecha": "Todos los domingos",
        "descripcion": "Mercado artesanal y de antigüedades en el barrio San Antonio. Artesanías, comida, música en vivo.",
        "actividades": ["Artesanías", "Antigüedades", "Comida típica", "Música"],
        "keywords": ["mercado", "san antonio", "artesanias", "domingo"]
    },
    {
        "nombre": "Ciclovía - Domingos y Festivos",
        "fecha": "Todos los domingos y festivos (7am-1pm)",
        "descripcion": "Cierran calles principales para ciclistas, patinadores y caminantes. Recorre el Boulevard del Río Cali, Avenida Colombia y más.",
        "actividades": ["Ciclismo", "Patinaje", "Caminata", "Ejercicio"],
        "keywords": ["ciclovia", "domingo", "bicicleta", "deporte", "ejercicio"]
    },
    {
        "nombre": "Galerías - Mercado de Alameda",
        "fecha": "Todos los días (especialmente fines de semana)",
        "descripcion": "El mercado más grande de Cali. Frutas tropicales, jugos, comida típica y ambiente popular caleño.",
        "actividades": ["Mercado", "Frutas tropicales", "Jugos naturales", "Comida típica"],
        "keywords": ["galerias", "alameda", "mercado", "frutas", "jugos"]
    }
]


# ============================================================================
# GASTRONOMIA
# ============================================================================

RESTAURANTES = {
    "platillos_voladores": {
        "nombre": "Platillos Voladores",
        "tipo": "Tradicional Valluna",
        "descripcion": "Restaurante icónico de comida tradicional del Valle del Cauca. Especialidad en sancocho de gallina y aborrajados.",
        "ubicacion": "Calle 3 Norte",
        "precio": "$$",
        "especialidad": "Sancocho de gallina, aborrajados, cholado",
        "keywords": ["tradicional", "valluna", "sancocho", "aborrajados"]
    },

    "ringlete": {
        "nombre": "Ringlete",
        "tipo": "Tradicional Valluna",
        "descripcion": "Cadena de restaurantes con comida típica valluna. Ambiente familiar y precios accesibles.",
        "ubicacion": "Múltiples sedes en Cali",
        "precio": "$-$$",
        "especialidad": "Bandeja paisa, sancocho, empanadas vallunas",
        "keywords": ["tradicional", "valluna", "familiar", "economico"]
    },

    "zahavi": {
        "nombre": "Zahavi",
        "tipo": "Alta cocina fusion",
        "descripcion": "Restaurante de alta cocina con fusión de sabores del Pacífico y técnicas modernas.",
        "ubicacion": "Granada",
        "precio": "$$$-$$$$",
        "especialidad": "Cocina del Pacífico fusión, mariscos",
        "keywords": ["alta", "cocina", "pacifico", "mariscos", "fusion"]
    }
}


# ============================================================================
# PLATOS TIPICOS
# ============================================================================

PLATOS_TIPICOS = {
    "sancocho_de_gallina": {
        "nombre": "Sancocho de Gallina",
        "descripcion": "Sopa tradicional con gallina criolla, yuca, plátano, mazorca y papa. Se sirve con arroz y aguacate.",
        "ingredientes": ["Gallina criolla", "Yuca", "Plátano verde", "Mazorca", "Cilantro"],
        "keywords": ["sancocho", "gallina", "sopa", "tradicional"]
    },

    "aborrajado": {
        "nombre": "Aborrajado",
        "descripcion": "Plátano maduro relleno de queso, envuelto en masa y frito. Dulce y salado a la vez.",
        "ingredientes": ["Plátano maduro", "Queso", "Harina de trigo"],
        "keywords": ["aborrajado", "platano", "queso", "frito", "dulce"]
    },

    "empanada_valluna": {
        "nombre": "Empanada Valluna",
        "descripcion": "Empanada grande de masa de maíz, rellena de papa y carne o pollo. Se sirve con ají.",
        "ingredientes": ["Masa de maíz", "Papa", "Carne o pollo", "Ají"],
        "keywords": ["empanada", "valluna", "maiz", "papa"]
    },

    "cholado": {
        "nombre": "Cholado",
        "descripcion": "Postre refrescante de hielo raspado con frutas tropicales, leche condensada y helado.",
        "ingredientes": ["Hielo raspado", "Lulo", "Mora", "Fresas", "Banano", "Leche condensada"],
        "keywords": ["cholado", "postre", "hielo", "frutas", "dulce"]
    },

    "champus": {
        "nombre": "Champús",
        "descripcion": "Bebida tradicional espesa hecha con maíz, lulo, piña, hojas de naranjo y panela.",
        "ingredientes": ["Maíz", "Lulo", "Piña", "Hojas de naranjo", "Panela"],
        "keywords": ["champus", "bebida", "tradicional", "maiz", "lulo"]
    }
}


# ============================================================================
# CONSEJOS PRACTICOS PARA TURISTAS
# ============================================================================

CONSEJOS_TURISTAS = {
    "transporte": {
        "titulo": "Transporte en Cali",
        "consejos": [
            "MIO: Sistema de transporte masivo. Tarjeta recargable necesaria.",
            "Taxis: Usar apps como Uber, Didi o InDriver por seguridad",
            "Centro: Muchos lugares accesibles a pie durante el día",
            "Evitar transporte público en la noche por seguridad"
        ]
    },

    "seguridad": {
        "titulo": "Consejos de Seguridad",
        "consejos": [
            "No mostrar objetos de valor en la calle",
            "Usar taxis de apps, no taxis de calle",
            "Evitar caminar solo en zonas poco transitadas",
            "Zonas turísticas como San Antonio son seguras de día",
            "Cerros (Cristo Rey, Tres Cruces): ir en grupo"
        ]
    },

    "clima": {
        "titulo": "Clima y Qué Llevar",
        "consejos": [
            "Clima cálido todo el año (23-30°C)",
            "Llevar ropa ligera, protector solar y gorra",
            "Hidratarse constantemente",
            "Lluvias esporádicas: llevar paraguas pequeño"
        ]
    },

    "dinero": {
        "titulo": "Dinero y Pagos",
        "consejos": [
            "Moneda: Peso Colombiano (COP)",
            "Muchos lugares aceptan tarjetas",
            "Llevar efectivo para lugares pequeños",
            "Cajeros automáticos disponibles en zonas turísticas",
            "Propinas: 10% sugerido en restaurantes"
        ]
    },

    "salsa": {
        "titulo": "Cali, Capital de la Salsa",
        "consejos": [
            "Zaperoco, Topa Tolondra, Tin Tin Deo: discotecas famosas",
            "Martes de 'salsoteca' en varios bares",
            "Escuelas de salsa ofrecen clases para turistas",
            "Delirio: show de salsa profesional muy recomendado"
        ]
    }
}


# ============================================================================
# FUNCIONES DE BUSQUEDA Y FILTRADO
# ============================================================================

def buscar_lugar(query: str) -> list:
    """
    Busca lugares turisticos por keywords.

    Args:
        query: Texto de busqueda (ej: "mirador", "iglesia", "vista")

    Returns:
        Lista de lugares que coinciden con la busqueda
    """
    query_lower = query.lower()
    resultados = []

    for lugar_id, lugar in LUGARES_TURISTICOS.items():
        # Buscar en keywords
        if any(keyword in query_lower for keyword in lugar['keywords']):
            resultados.append(lugar)
        # O en nombre/descripcion
        elif query_lower in lugar['nombre'].lower() or query_lower in lugar['descripcion'].lower():
            resultados.append(lugar)

    return resultados


def buscar_por_categoria(categoria: str) -> list:
    """
    Filtra lugares por categoria.

    Categorias disponibles:
    - monumento
    - arte_publico
    - espacio_publico
    - barrio_historico
    - iglesia
    - zoologico
    - museo
    - mirador
    """
    return [
        lugar for lugar in LUGARES_TURISTICOS.values()
        if lugar['categoria'] == categoria
    ]


def get_lugar_detalle(nombre_o_id: str) -> dict:
    """
    Obtiene detalles completos de un lugar especifico.
    """
    # Buscar por ID primero
    if nombre_o_id in LUGARES_TURISTICOS:
        return LUGARES_TURISTICOS[nombre_o_id]

    # Buscar por nombre
    for lugar in LUGARES_TURISTICOS.values():
        if nombre_o_id.lower() in lugar['nombre'].lower():
            return lugar

    return None


async def generar_contexto_conocimiento(pregunta_usuario: str) -> str:
    """
    Genera contexto relevante de la knowledge base basado en la pregunta del usuario.

    Este contexto se pasara a Gemini para que pueda responder con informacion
    especifica y actualizada sobre Cali.

    Args:
        pregunta_usuario: La pregunta o mensaje del usuario

    Returns:
        String con contexto relevante formateado
    """
    contexto_partes = []

    # Buscar lugares relevantes
    lugares_relevantes = buscar_lugar(pregunta_usuario)
    if lugares_relevantes:
        contexto_partes.append("=== LUGARES TURISTICOS RELEVANTES ===\n")
        for lugar in lugares_relevantes[:3]:  # Max 3 lugares
            contexto_partes.append(
                f"📍 {lugar['nombre']} ({lugar['categoria']})\n"
                f"   {lugar['descripcion']}\n"
                f"   📍 Ubicación: {lugar['ubicacion']}\n"
            )
            # Agregar GPS y Google Maps si existen
            if 'gps' in lugar:
                contexto_partes.append(
                    f"   🗺️ GPS: {lugar['gps']['lat']}, {lugar['gps']['lon']}\n"
                )
            if 'google_maps' in lugar:
                contexto_partes.append(
                    f"   📱 Google Maps: {lugar['google_maps']}\n"
                )
            contexto_partes.append(
                f"   ⏰ Horario: {lugar['horario']}\n"
                f"   💰 Costo: {lugar['costo']}\n"
                f"   💡 Tips: {lugar['tips']}\n\n"
            )

    # Buscar platos si pregunta sobre comida
    if any(word in pregunta_usuario.lower() for word in ['comida', 'comer', 'restaurante', 'plato', 'gastronomia']):
        contexto_partes.append("=== GASTRONOMIA TIPICA ===\n")
        for plato_id, plato in list(PLATOS_TIPICOS.items())[:3]:
            contexto_partes.append(
                f"🍽️ {plato['nombre']}: {plato['descripcion']}\n"
            )
        contexto_partes.append("\n")

    # Buscar eventos si pregunta sobre festivales/eventos
    if any(word in pregunta_usuario.lower() for word in ['evento', 'festival', 'feria', 'fiesta', 'celebracion', 'agenda', 'actividad']):
        # FASE 3.2: Intentar obtener eventos actualizados de VisitCali.travel
        try:
            eventos_actuales = await obtener_contexto_eventos()
            if eventos_actuales:
                contexto_partes.append(eventos_actuales)
            else:
                # Fallback a eventos hardcoded
                contexto_partes.append("=== EVENTOS IMPORTANTES (Calendario Anual) ===\n")
                for evento in EVENTOS:
                    contexto_partes.append(
                        f"🎉 {evento['nombre']} ({evento['fecha']})\n"
                        f"   {evento['descripcion']}\n\n"
                    )
        except Exception as e:
            logger.error(f"Error obteniendo eventos scrapeados: {e}")
            # Fallback a eventos hardcoded
            contexto_partes.append("=== EVENTOS IMPORTANTES (Calendario Anual) ===\n")
            for evento in EVENTOS:
                contexto_partes.append(
                    f"🎉 {evento['nombre']} ({evento['fecha']})\n"
                    f"   {evento['descripcion']}\n\n"
                )

    # Agregar consejo general sobre salsa si se menciona
    if 'salsa' in pregunta_usuario.lower() or 'bailar' in pregunta_usuario.lower():
        contexto_partes.append("=== SALSA EN CALI ===\n")
        for consejo in CONSEJOS_TURISTAS['salsa']['consejos']:
            contexto_partes.append(f"💃 {consejo}\n")
        contexto_partes.append("\n")

    # NUEVO: Agregar información de RAG (guías turísticas JSONL)
    if RAG_AVAILABLE:
        try:
            rag_context = get_context_for_query(pregunta_usuario, max_chunks=2)
            if rag_context:
                contexto_partes.append(rag_context)
                logger.info(f"Agregado contexto RAG ({len(rag_context)} chars)")
        except Exception as e:
            logger.warning(f"Error obteniendo contexto RAG: {e}")

    # NUEVO: Agregar información del clima si es relevante
    if WEATHER_API_AVAILABLE:
        if any(word in pregunta_usuario.lower() for word in ['clima', 'tiempo', 'temperatura', 'lluvia', 'sol', 'calor', 'frio', 'evento']):
            try:
                clima_context = await generar_contexto_clima()
                if clima_context:
                    contexto_partes.append("\n" + clima_context + "\n")
                    logger.info("Agregado contexto de clima")
            except Exception as e:
                logger.warning(f"Error obteniendo contexto clima: {e}")

    # NUEVO: Agregar información de tráfico si es relevante
    if TRAFFIC_API_AVAILABLE:
        if any(word in pregunta_usuario.lower() for word in ['llegar', 'ir', 'ruta', 'transporte', 'trafico', 'bus', 'taxi', 'mio', 'como voy']):
            try:
                trafico_context = await generar_contexto_trafico()
                if trafico_context:
                    contexto_partes.append("\n" + trafico_context + "\n")
                    logger.info("Agregado contexto de tráfico")
            except Exception as e:
                logger.warning(f"Error obteniendo contexto tráfico: {e}")

    # NUEVO: Agregar centros comerciales si pregunta por shopping
    if any(word in pregunta_usuario.lower() for word in ['comprar', 'shopping', 'tienda', 'centro comercial', 'souvenir']):
        try:
            from shopping_api import CENTROS_COMERCIALES_CALI
            contexto_partes.append("\n=== PRINCIPALES CENTROS COMERCIALES ===\n")
            for _, cc in list(CENTROS_COMERCIALES_CALI.items())[:3]:
                contexto_partes.append(f"🛍️ {cc['nombre']}: {cc['descripcion'][:100]}...\n")
            contexto_partes.append("\n")
        except Exception as e:
            logger.warning(f"Error agregando centros comerciales: {e}")

    return "".join(contexto_partes) if contexto_partes else ""
