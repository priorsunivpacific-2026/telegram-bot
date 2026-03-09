"""
ADK Agents Package - Bot Turístico de Cali
===========================================

Este paquete contiene los agentes ADK (Agent Development Kit) de Google
para el bot turístico de Cali.

USO:
    from adk_agents import root_agent
    
    # Ejecutar con ADK Runner
    runner = Runner(agent=root_agent, app_name="cali_bot", session_service=session_service)
"""

from .root_agent import root_agent

# Exportar también sub-agentes individuales si se necesitan
from .lugares_agent import lugares_agent
from .eventos_agent import eventos_agent
from .transporte_agent import transporte_agent

__all__ = [
    "root_agent",
    "lugares_agent", 
    "eventos_agent",
    "transporte_agent",
]
