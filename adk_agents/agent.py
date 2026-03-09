"""
Agent entry point for ADK Web - Bot Turístico de Cali
======================================================

Este archivo es el punto de entrada para el comando `adk web`.
ADK busca una variable llamada `root_agent` en este archivo.
"""

# Importar el agente coordinador
from adk_agents.root_agent import root_agent

# Exportar para que ADK lo encuentre
__all__ = ["root_agent"]
