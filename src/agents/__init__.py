"""
Venture Factory V2.6.1 — Agents Package
=======================================

Contains the multi-agent debate swarm engine.
"""

from .swarm import (
    run_swarm,
    run_cross_check,
    GodModeSwarm,
    SwarmResult,
    LANGCHAIN_AVAILABLE,
)

__all__ = [
    "run_swarm",
    "run_cross_check",
    "GodModeSwarm",
    "SwarmResult",
    "LANGCHAIN_AVAILABLE",
]
