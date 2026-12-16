"""Screened-WKB comparison harness (Review 03 M11).

Kept out of the 30-theory registry. Outputs are model estimates, not
measurements, and must not feed scoring, EQ-OPEN discharge, claim tiers, or
``lenr_proved``. EQPET Vs rows are labelled hypothesis potentials.
"""
from .report import screened_wkb_comparison_report

__all__ = ["screened_wkb_comparison_report"]
