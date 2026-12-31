"""
Electron Screening Theory Module

Refactored from ``unified_lenr_model._calculate_electron_screening()`` into a
standalone :class:`TheoryModule` implementation.

Physics (Section 2.1):
    Electron screening in the host lattice reduces the effective Coulomb
    barrier by a material-dependent potential (tens to hundreds of eV; cited
    ranges in screening_data.py, e.g. Pd typical 800 eV), exponentially
    enhancing low-energy tunnelling rates.

    U_s = Z₁Z₂e² / (4πε₀ λ_D)
    f_screen = exp(π η U_s / E)
"""

from __future__ import annotations

import logging
import math
from typing import Any, Dict, List, Optional

from scipy import constants as const

from app.physics_engine.theory_protocol import (
    TheoryContribution,
    TheoryMetadata,
)
from app.physics_engine.screening_kernel import (
    applied_screening_factor,
    compute_screening_enhancement,
    screening_omission_annotation,
)
from app.physics.electron_screening import classify_screening_regime

logger = logging.getLogger(__name__)

# Physical constants
HBAR = const.hbar
E_CHARGE = const.e
KB = const.k
EPS0 = const.epsilon_0
ME = const.m_e
MP = const.m_p
ALPHA = const.alpha
C = const.c


class ElectronScreeningTheory:
    """Debye electron screening enhancement for LENR tunnelling."""

    # -- TheoryModule protocol properties ----------------------------------

    @property
    def theory_id(self) -> str:
        return "electron_screening"

    @property
    def theory_name(self) -> str:
        return "Electron Screening"

    @property
    def description(self) -> str:
        return (
            "Electron screening in the host lattice reduces the effective "
            "Coulomb barrier by a material-dependent cited potential (tens to "
            "hundreds of eV), exponentially enhancing low-energy tunnelling."
        )

    @property
    def configurable_parameters(self) -> Dict[str, Any]:
        return {
            "Z1": {"default": 1, "description": "Charge number of reactant 1"},
            "Z2": {"default": 1, "description": "Charge number of reactant 2"},
            "screening_model": {
                "default": "thomas_fermi",
                "description": "Screening model",
                "options": ["debye", "thomas_fermi", "strong", "anomalous"],
            },
            "material": {"default": "palladium", "description": "Host material"},
        }

    # -- TheoryModule protocol methods -------------------------------------

    def is_applicable(self, conditions: Dict[str, float]) -> bool:
        temperature = conditions.get("temperature", 0)
        electron_density = conditions.get("electron_density", 0)
        return temperature > 0 and electron_density > 0

    def calculate(
        self,
        conditions: Dict[str, float],
        config: Optional[Dict[str, Any]] = None,
    ) -> TheoryContribution:
        config = config or {}
        T = conditions.get("temperature", 300.0)
        n_e = conditions.get("electron_density", 6.8e28)
        Z1 = config.get("Z1", 1)
        Z2 = config.get("Z2", 1)
        host, host_source = _host_material(conditions, config)

        if not self.is_applicable(conditions):
            return self._neutral("Conditions outside applicability range")

        report = compute_screening_enhancement(
            temperature_k=T,
            material=host,
            z1=int(Z1),
            z2=int(Z2),
        )
        U_screen_ev = float(report["screening_potential_ev"])
        E_thermal_ev = float(report["thermal_energy_ev"])
        lambda_d = math.sqrt(EPS0 * KB * T / (n_e * E_CHARGE**2))

        # D3: the Rydberg multiplier is a labelled diagnostic. It does not
        # enter the composed screening factor.
        rydberg_enh_factor = _rydberg_diagnostic(config, T)

        applied = applied_screening_factor(report)
        omission = screening_omission_annotation(report)
        omitted = not omission["entered_product"]

        threshold_met = U_screen_ev > 10.0
        confidence = min(1.0, U_screen_ev / 100.0) if threshold_met else U_screen_ev / 100.0
        if omitted:
            confidence = 0.0

        regime = classify_screening_regime(U_screen_ev, E_thermal_ev)

        validation_flags: list[str] = []
        if U_screen_ev > 800:
            validation_flags.append(
                f"screening potential {U_screen_ev:.0f} eV exceeds experimental "
                f"range (max ~800 eV for Pd-D, Kasagi et al.)"
            )
        if omitted:
            validation_flags.append(
                "Assenbaum factor omitted: "
                f"{report['physical_status']} "
                f"(U_e/E={report['ue_over_e']}, license ceiling "
                f"{report['accuracy_max_ue_over_e']}). "
                "The composed multiplier is 1 and carries this omission reason."
            )

        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            enhancement_factor=applied,
            reaction_rate_modifier=applied,
            energy_output_watts=0.0,
            observables={
                "screening_potential_eV": float(U_screen_ev),
                "debye_length_nm": float(lambda_d * 1e9),
                "screening_regime": str(regime["regime"]),
                "salpeter_valid": bool(regime["salpeter_valid"]),
                "rydberg_enhancement_factor": rydberg_enh_factor,
                "rydberg_applied": False,
                "accuracy_licensed": bool(report["accuracy_licensed"]),
                "physical_status": str(report["physical_status"]),
                "applied_screening_factor": float(applied),
                "log10_enhancement_raw": float(report["log10_enhancement_raw"]),
                "ue_over_e": report["ue_over_e"],
                "host_material": host,
                "host_material_source": host_source,
                "validation_flags": validation_flags,
                "product_He4": 1.0,
                "product_neutrons": 0.0,
                "product_gamma": 0.0,
            },
            parameters_used={
                "temperature": T,
                "electron_density": n_e,
                "Z1": Z1,
                "Z2": Z2,
                "host_material": host,
            },
            is_applicable=True,
            confidence=confidence,
            references=[
                "Assenbaum H.J. et al. (1987), Z. Phys. A 327, 461 — Assenbaum1987",
                "Ichimaru S. (1993), Rev. Mod. Phys. 65, 255 — ichimaru1993",
            ],
            primary_sources=[
                "Assenbaum H.J. et al. (1987), Z. Phys. A 327, 461 — Assenbaum1987",
                "Ichimaru S. (1993), Rev. Mod. Phys. 65, 255 — ichimaru1993",
            ],
            theory_model_version="electron_screening_kernel_v2",
            author_equations_vs_simulator_approximations={
                "salpeter_screening": "author_equations_approx",
                "role": "shared_mechanism_not_named_lenr_author",
            },
            source_domain_limits=[
                "Shared condensed-matter screening layer; not a named LENR author theory.",
                "Physical Assenbaum factor enters composition only when the accuracy license "
                "0 <= U_e/E <= 0.1 holds (EQ-ASSEN-ACC-01). Otherwise the composed multiplier is 1 "
                "and the omission reason is recorded.",
                "The Rydberg multiplier is a diagnostic and is not applied to U_e or the enhancement.",
                "Anomalous metal U_e above the ~25 eV adiabatic gas-target floor is RR-007 "
                "cited-range physics, distinct from Assenbaum domain validity.",
                "Anomalous U_e > ~800 eV flagged outside Kasagi Pd-D range.",
            ],
            model_fidelity="approximate",
            empirical_support="domain_limited",
        )

    def get_metadata(self) -> TheoryMetadata:
        return TheoryMetadata(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            description=self.description,
            configurable_parameters=self.configurable_parameters,
            references=[
                "Assenbaum H.J. et al. (1987), Z. Phys. A 327, 461 — Assenbaum1987",
                "Ichimaru S. (1993), Rev. Mod. Phys. 65, 255 — ichimaru1993",
            ],
            category="primary",
            primary_sources=[
                "Assenbaum H.J. et al. (1987), Z. Phys. A 327, 461 — Assenbaum1987",
                "Ichimaru S. (1993), Rev. Mod. Phys. 65, 255 — ichimaru1993",
            ],
            theory_model_version="electron_screening_kernel_v2",
            model_fidelity="approximate",
            empirical_support="domain_limited",
            control_role="shared_mechanism",
        )

    def _neutral(self, reason: str) -> TheoryContribution:
        logger.debug("ElectronScreening not applicable: %s", reason)
        return TheoryContribution(
            theory_id=self.theory_id,
            theory_name=self.theory_name,
            is_applicable=False,
            confidence=0.0,
        )


def _host_material(conditions: Dict[str, Any], config: Dict[str, Any]) -> tuple[str, str]:
    """Host key for the cited screening potential. The run host wins over config."""
    run_host = conditions.get("host_material")
    if isinstance(run_host, str) and run_host.strip():
        return run_host.strip().lower().replace(" ", "_"), "conditions"
    configured = config.get("material")
    if isinstance(configured, str) and configured.strip():
        return configured.strip().lower().replace(" ", "_"), "config"
    return "palladium", "default_assumed"


def _rydberg_diagnostic(config: Dict[str, Any], temperature_k: float) -> float:
    """Unapplied Rydberg diagnostic. Failures leave the factor at 1."""
    try:
        from app.physics.rydberg_matter import (
            calculate_formation_probability,
            calculate_rydberg_enhancement,
        )
    except Exception:
        logger.debug("Rydberg matter integration unavailable, skipping")
        return 1.0
    probability = calculate_formation_probability(temperature_k, 1e7)
    if probability <= 0.01:
        return 1.0
    enhancement = calculate_rydberg_enhancement(
        config.get("rydberg_n", 10),
        config.get("rydberg_density", 1e24),
        temperature_k,
    )
    return 1.0 + min(enhancement * probability, 1e4) * 0.001
