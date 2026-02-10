"""
Atlas Cycle: Unified autonomous engine for end-to-end scientific discovery.

A framework that orchestrates hypothesis generation, experimental verification,
and iterative evolution across computational and empirical scientific domains
with persistent memory and parallel optimization.
"""

from atlas_cycle.core.config import Config
from atlas_cycle.engine import DiscoveryEngine

__version__ = "0.1.0"
__all__ = ["DiscoveryEngine", "Config"]
