"""
Equation catalog — primary: Lightfoot-Lambda Protocol (LLP).
"""

from .catalog import EQUATION_CATALOG, EquationSpec, catalog_stats, get_equation, list_equations
from .lambda_protocol import (
    LambdaLightfootProtocol,
    LambdaMode,
    LambdaProtocolState,
    MeshGraph,
    MeshNode,
    command_integrity,
    composite_objective,
    optimize_lambda,
    signal_dynamics,
)

__all__ = [
    "EQUATION_CATALOG",
    "EquationSpec",
    "catalog_stats",
    "get_equation",
    "list_equations",
    "LambdaLightfootProtocol",
    "LambdaMode",
    "LambdaProtocolState",
    "MeshGraph",
    "MeshNode",
    "command_integrity",
    "composite_objective",
    "optimize_lambda",
    "signal_dynamics",
]
