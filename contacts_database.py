"""
Base de datos de contactos de proveedores turísticos en Cali
- Tour operadores
- Hoteles
- Servicios turísticos

Información obtenida de scraping de visitcali.travel y lighthousetours.co
Última actualización: 2025-10-28
"""

from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# TOUR OPERADORES
# ============================================================================

TOUR_OPERATORS = {
    "lighthouse_tours": {
        "nombre": "Lighthouse Tours Cali",
        "descripcion": "Tour operador líder en Cali, ofreciendo experiencias únicas y auténticas",
        "email": "lighthousetours.co@gmail.com",
        "telefono": "+573147356197",
        "whatsapp": "+573147356197",
        "whatsapp_link": "https://wa.link/eus4l4",
        "website": "https://lighthousetours.co",
        "horario": "Soporte online 24/7",
        "tours_disponibles": [
            "Cali City Tour",
            "Narcos Tour: Cali Cartel",
            "Street Food Tour",
            "Comuna 20 Tour",
            "Party Bus",
            "Historical Walking Tour",
            "El Mulato Cabaret",
            "San Cipriano Day Trip",
            "Canyoning Cali"
        ],
        "rango_precios": "$50,000 - $1,300,000 COP",
        "especialidad": "Tours culturales, gastronómicos y de aventura",
        "idiomas": ["Español", "Inglés"],
        "tipo": "tour_operator"
    },
    "grupo_vas_a_viajar": {
        "nombre": "Grupo Vas A Viajar S.A.S",
        "descripcion": "Agencia de viajes y tour operador en Cali",
        "email": None,  # No disponible en scraping
        "telefono": "+573158402061",
        "whatsapp": "+573158402061",
        "whatsapp_link": None,
        "website": None,
        "direccion": "Carrera 66 B 1 C 07 Barrio La Cascada, Cali",
        "horario": "Lunes a Viernes 8am-6pm",
        "tours_disponibles": [],
        "especialidad": "Viajes nacionales e internacionales",
        "idiomas": ["Español"],
        "tipo": "tour_operator"
    }
}


# ============================================================================
# HOTELES
# ============================================================================

HOTELS = {
    "intercontinental_cali": {
        "nombre": "InterContinental Cali",
        "categoria": "5 estrellas",
        "descripcion": "Hotel de lujo en Cali, parte de IHG Hotels",
        "email": "CaliConcierge@Intercontinental.com",
        "email_reservas": "CaliConcierge@Intercontinental.com",
        "telefono": "+57-602-8823225",
        "whatsapp": None,
        "website": "https://www.ihg.com/intercontinental/hotels/us/en/cali/cloha/hoteldetail",
        "direccion": "Avenida Colombia #2-72, Cali, 760044",
        "ubicacion_gps": {"lat": 3.4520, "lon": -76.5320},
        "servicios": ["Spa", "Restaurante", "Bar", "Piscina", "Gimnasio", "WiFi"],
        "rango_precios": "$300,000 - $800,000 COP por noche",
        "tipo": "hotel"
    },
    "nh_cali_royal": {
        "nombre": "NH Cali Royal",
        "categoria": "4 estrellas",
        "descripcion": "Hotel NH en zona tranquila cerca de áreas turísticas",
        "email": None,  # Consultar en website
        "email_reservas": None,
        "telefono": None,
        "whatsapp": None,
        "website": "https://www.nh-hotels.com/en/hotels/cali",
        "direccion": "Cali, Colombia",
        "servicios": ["Restaurante", "WiFi", "Business Center"],
        "rango_precios": "$200,000 - $500,000 COP por noche",
        "tipo": "hotel"
    },
    "hampton_by_hilton_cali": {
        "nombre": "Hampton by Hilton Cali",
        "categoria": "3-4 estrellas",
        "descripcion": "Hotel Hampton by Hilton en Cali",
        "email": None,
        "email_reservas": None,
        "telefono": None,
        "whatsapp": None,
        "website": "https://www.hilton.com",
        "direccion": "Cali, Colombia",
        "servicios": ["Desayuno incluido", "WiFi", "Gimnasio"],
        "rango_precios": "$150,000 - $400,000 COP por noche",
        "tipo": "hotel"
    }
}


# ============================================================================
# INFORMACIÓN TURÍSTICA OFICIAL
# ============================================================================

OFFICIAL_TOURISM_INFO = {
    "secretaria_turismo": {
        "nombre": "Secretaría de Turismo de Cali",
        "descripcion": "Punto oficial de información turística",
        "whatsapp": "+573015423400",
        "website": "https://www.visitcali.travel",
        "direccion": "Avenida 2N #2N-22",
        "horario": "Lunes a Viernes, 9am-12:30pm, 2pm-5pm",
        "servicios": ["Información turística", "Mapas", "Guías", "Orientación"],
        "tipo": "official_info"
    },
    "pit_centro_cultural": {
        "nombre": "PIT Centro Cultural",
        "descripcion": "Punto de Información Turística Centro Cultural",
        "direccion": "Carrera 4 con Calle 6",
        "horario": "Lunes a Viernes, 9am-12:30pm, 2pm-5:30pm",
        "tipo": "official_info"
    },
    "pit_san_antonio": {
        "nombre": "PIT Colina de San Antonio",
        "descripcion": "Punto de Información Turística San Antonio",
        "direccion": "Carrera 10 con Calle 1 Oeste",
        "horario": "Martes a Domingo, 10:30am-12:30pm, 2pm-5:30pm",
        "tipo": "official_info"
    },
    "pit_terminal": {
        "nombre": "PIT Terminal de Transporte",
        "descripcion": "Punto de Información Turística Terminal",
        "direccion": "Calle 30N #2AN-29",
        "horario": "Lunes a Sábado, 9am-12:30pm, 2pm-5pm",
        "tipo": "official_info"
    },
    "pit_zoologico": {
        "nombre": "PIT Zoológico de Cali",
        "descripcion": "Punto de Información Turística Zoológico",
        "direccion": "Carrera 2a Oeste",
        "horario": "Martes a Domingo, 9am-12:30pm, 2pm-4:30pm",
        "tipo": "official_info"
    }
}


# ============================================================================
# FUNCIONES DE BÚSQUEDA Y OBTENCIÓN DE CONTACTOS
# ============================================================================

def get_all_contacts() -> Dict:
    """
    Obtiene todos los contactos disponibles

    Returns:
        Dict con todos los contactos organizados por tipo
    """
    return {
        "tour_operators": TOUR_OPERATORS,
        "hotels": HOTELS,
        "official_info": OFFICIAL_TOURISM_INFO
    }


def search_contact_by_name(name: str) -> Optional[Dict]:
    """
    Busca un contacto por nombre (búsqueda flexible)

    Args:
        name: Nombre del servicio o proveedor

    Returns:
        Dict con información del contacto o None si no se encuentra
    """
    name_lower = name.lower()

    # Buscar en tour operators
    for key, contact in TOUR_OPERATORS.items():
        if name_lower in contact["nombre"].lower() or name_lower in key:
            return {**contact, "id": key, "categoria": "tour_operator"}

    # Buscar en hoteles
    for key, contact in HOTELS.items():
        if name_lower in contact["nombre"].lower() or name_lower in key:
            return {**contact, "id": key, "categoria": "hotel"}

    # Buscar en información oficial
    for key, contact in OFFICIAL_TOURISM_INFO.items():
        if name_lower in contact["nombre"].lower() or name_lower in key:
            return {**contact, "id": key, "categoria": "official_info"}

    return None


def get_contact_by_tour(tour_name: str) -> Optional[Dict]:
    """
    Obtiene contacto del operador que ofrece un tour específico

    Args:
        tour_name: Nombre del tour

    Returns:
        Dict con información del contacto o None
    """
    tour_name_lower = tour_name.lower()

    for key, operator in TOUR_OPERATORS.items():
        tours = operator.get("tours_disponibles", [])
        for tour in tours:
            if tour_name_lower in tour.lower():
                return {**operator, "id": key, "categoria": "tour_operator"}

    return None


def get_all_tour_operators() -> List[Dict]:
    """
    Obtiene lista de todos los tour operadores

    Returns:
        Lista de tour operadores con sus contactos
    """
    return [
        {**operator, "id": key}
        for key, operator in TOUR_OPERATORS.items()
    ]


def get_all_hotels() -> List[Dict]:
    """
    Obtiene lista de todos los hoteles

    Returns:
        Lista de hoteles con sus contactos
    """
    return [
        {**hotel, "id": key}
        for key, hotel in HOTELS.items()
    ]


def format_contact_info(contact: Dict) -> str:
    """
    Formatea la información de contacto en texto legible

    Args:
        contact: Dict con información del contacto

    Returns:
        String formateado con la información
    """
    lines = [f"**{contact.get('nombre', 'Servicio Turístico')}**"]

    if contact.get('descripcion'):
        lines.append(f"📝 {contact['descripcion']}")

    if contact.get('email'):
        lines.append(f"📧 Email: {contact['email']}")

    if contact.get('telefono'):
        lines.append(f"📞 Teléfono: {contact['telefono']}")

    if contact.get('whatsapp'):
        lines.append(f"💬 WhatsApp: {contact['whatsapp']}")
        if contact.get('whatsapp_link'):
            lines.append(f"   Link directo: {contact['whatsapp_link']}")

    if contact.get('website'):
        lines.append(f"🌐 Website: {contact['website']}")

    if contact.get('direccion'):
        lines.append(f"📍 Dirección: {contact['direccion']}")

    if contact.get('horario'):
        lines.append(f"🕐 Horario: {contact['horario']}")

    return "\n".join(lines)


def get_primary_contact_method(contact: Dict) -> Dict[str, str]:
    """
    Obtiene el método de contacto principal disponible

    Args:
        contact: Dict con información del contacto

    Returns:
        Dict con tipo y valor del contacto principal
    """
    # Prioridad: WhatsApp > Email > Teléfono
    if contact.get('whatsapp'):
        return {
            "type": "whatsapp",
            "value": contact['whatsapp'],
            "link": contact.get('whatsapp_link', f"https://wa.me/{contact['whatsapp'].replace('+', '')}")
        }

    if contact.get('email'):
        return {
            "type": "email",
            "value": contact['email'],
            "link": f"mailto:{contact['email']}"
        }

    if contact.get('telefono'):
        return {
            "type": "phone",
            "value": contact['telefono'],
            "link": f"tel:{contact['telefono']}"
        }

    # Fallback a website
    if contact.get('website'):
        return {
            "type": "website",
            "value": contact['website'],
            "link": contact['website']
        }

    return {
        "type": "none",
        "value": "No disponible",
        "link": None
    }


def get_stats() -> Dict:
    """
    Obtiene estadísticas de la base de datos de contactos

    Returns:
        Dict con estadísticas
    """
    return {
        "tour_operators": len(TOUR_OPERATORS),
        "hotels": len(HOTELS),
        "official_info": len(OFFICIAL_TOURISM_INFO),
        "total": len(TOUR_OPERATORS) + len(HOTELS) + len(OFFICIAL_TOURISM_INFO)
    }


# ============================================================================
# FUNCIÓN DE PRUEBA
# ============================================================================

def main():
    """Función de prueba"""
    print("📞 Base de Datos de Contactos Turísticos - Cali\n")

    stats = get_stats()
    print(f"📊 Estadísticas:")
    print(f"   Tour Operadores: {stats['tour_operators']}")
    print(f"   Hoteles: {stats['hotels']}")
    print(f"   Puntos Oficiales: {stats['official_info']}")
    print(f"   Total contactos: {stats['total']}\n")

    print("🏢 Tour Operadores:")
    for operator in get_all_tour_operators():
        print(f"\n{format_contact_info(operator)}\n")

    print("\n🏨 Hoteles:")
    for hotel in get_all_hotels():
        print(f"\n{format_contact_info(hotel)}\n")

    print("\n🔍 Búsqueda de contacto: 'lighthouse'")
    contact = search_contact_by_name("lighthouse")
    if contact:
        print(format_contact_info(contact))
        print(f"\nMétodo de contacto principal: {get_primary_contact_method(contact)}")

    print("\n🔍 Búsqueda por tour: 'narcos'")
    contact = get_contact_by_tour("narcos")
    if contact:
        print(format_contact_info(contact))


if __name__ == "__main__":
    main()
