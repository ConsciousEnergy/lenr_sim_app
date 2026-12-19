"""Standalone deterministic base-Langevin paper-reproduction benchmark.

Kept out of the 30-theory registry. Outputs are paper model estimates, not
measurements, and must not feed scoring, EQ-OPEN discharge, claim tiers, or
``lenr_proved``. Completes the ARA P1 ``langevin_tsc_condensation_trajectory``
scaffold as a benchmark, not as a scored theory.
"""
from .report import langevin_base_benchmark_report

__all__ = ["langevin_base_benchmark_report"]
