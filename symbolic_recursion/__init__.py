"""Symbolic Recursion as a Meta-Operator for Coherence in Complex Systems."""

from .kernel import (
    SymbolicRecursionKernel,
    MetaOperator,
    composite_q,
    forcing_functions,
)
from .coherence import coherence_retention, benchmark_operators

__all__ = [
    "SymbolicRecursionKernel",
    "MetaOperator",
    "composite_q",
    "forcing_functions",
    "coherence_retention",
    "benchmark_operators",
]