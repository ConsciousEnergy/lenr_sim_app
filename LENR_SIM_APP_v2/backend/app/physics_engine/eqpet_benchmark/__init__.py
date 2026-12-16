"""Standalone EQPET / GWF2 / HMEQPET paper-reproduction benchmark.

Kept out of the 30-theory registry. Outputs are paper model estimates, not
measurements, and must not feed scoring, EQ-OPEN discharge, claim tiers, or
``lenr_proved``.
"""
from .report import eqpet_barrier_benchmark_report

__all__ = ["eqpet_barrier_benchmark_report"]
