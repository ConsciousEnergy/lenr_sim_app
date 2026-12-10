"""Covariance-aware first-order rate uncertainty (Review 02 R2-04 / F06).

Rate density: r = n1 n2 K f p / (1 + δ12). For strictly positive factors,
Var(ln r) ≈ 1ᵀ Cov(z) 1 with z = ln(factors). Shared density latent (n1=n2=n)
uses coefficient 2: 10% common density → 20% first-order relative uncertainty,
not independent RSS √2×10%.

Never fabricates missing σ or correlations. Does not close EQ-OPEN-*.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, Mapping, Optional, Sequence, Tuple


@dataclass(frozen=True)
class RateUncertaintyResult:
    """Covariance-aware (or refused) relative uncertainty for a positive rate."""

    relative_uncertainty: Optional[float]
    var_ln_rate: Optional[float]
    method: str
    reason: Optional[str] = None
    density_contribution: Optional[float] = None

    def as_dict(self) -> Dict[str, object]:
        return {
            "relative_uncertainty": self.relative_uncertainty,
            "var_ln_rate": self.var_ln_rate,
            "method": self.method,
            "reason": self.reason,
            "density_contribution": self.density_contribution,
        }


def refuse_fabricated_uncertainty(
    *,
    sigma: Optional[float],
    provenance: Optional[str] = None,
    allow_missing: bool = True,
) -> Dict[str, object]:
    """Refuse invented σ. Missing is OK when allow_missing; never invent a default."""
    if sigma is None:
        if allow_missing:
            return {"ok": True, "reason": None, "sigma": None}
        return {"ok": False, "reason": "uncertainty_missing", "sigma": None}
    value = float(sigma)
    if not math.isfinite(value) or value <= 0.0:
        return {"ok": False, "reason": "uncertainty_non_positive", "sigma": None}
    if provenance is None:
        return {
            "ok": False,
            "reason": "uncertainty_provenance_required",
            "sigma": None,
        }
    return {"ok": True, "reason": None, "sigma": value}


def independent_rss_relative_uncertainty(
    relative_uncertainties: Sequence[float],
) -> Optional[float]:
    """Legacy independent-error RSS: √Σ s_i². Returns None if any input invalid."""
    parts = []
    for raw in relative_uncertainties:
        s = float(raw)
        if not math.isfinite(s) or s < 0.0:
            return None
        parts.append(s)
    if not parts:
        return None
    return float(math.sqrt(sum(s * s for s in parts)))


def covariance_aware_rate_uncertainty(
    *,
    relative_uncertainties: Mapping[str, float],
    correlations: Optional[Mapping[Tuple[str, str], float]] = None,
    identical_density_keys: Optional[Tuple[str, str]] = None,
) -> RateUncertaintyResult:
    """First-order Var(ln r) for strictly positive multiplicative factors.

    ``identical_density_keys`` (e.g. ``(\"n1\", \"n2\")``) folds both densities
    into one latent with coefficient 2 (r ∝ n²). Separate relative uncertainties
    must match. Pairwise correlations default to 0 when omitted.
    """
    if not relative_uncertainties:
        return RateUncertaintyResult(
            relative_uncertainty=None,
            var_ln_rate=None,
            method="refused",
            reason="empty_uncertainty_map",
        )

    factors = {k: float(v) for k, v in relative_uncertainties.items()}
    for key, value in factors.items():
        if not math.isfinite(value):
            return RateUncertaintyResult(
                relative_uncertainty=None,
                var_ln_rate=None,
                method="refused",
                reason=f"non_finite:{key}",
            )
        if value < 0.0:
            return RateUncertaintyResult(
                relative_uncertainty=None,
                var_ln_rate=None,
                method="refused",
                reason=f"negative_uncertainty:{key}",
            )

    coeffs: Dict[str, float] = {name: 1.0 for name in factors}
    density_contribution: Optional[float] = None

    if identical_density_keys is not None:
        a, b = identical_density_keys
        if a not in factors or b not in factors:
            return RateUncertaintyResult(
                relative_uncertainty=None,
                var_ln_rate=None,
                method="refused",
                reason="identical_density_keys_missing",
            )
        if abs(factors[a] - factors[b]) > 1e-15:
            return RateUncertaintyResult(
                relative_uncertainty=None,
                var_ln_rate=None,
                method="refused",
                reason="identical_density_uncertainties_disagree",
            )
        coeffs[a] = 2.0
        del coeffs[b]
        density_contribution = 2.0 * float(factors[a])

    active = list(coeffs.keys())
    n = len(active)
    sigma = [coeffs[name] * float(factors[name]) for name in active]
    corr_map = dict(correlations or {})
    cov = [[0.0] * n for _ in range(n)]
    for i, ni in enumerate(active):
        for j, nj in enumerate(active):
            if i == j:
                cov[i][j] = sigma[i] * sigma[i]
                continue
            rho = corr_map.get((ni, nj), corr_map.get((nj, ni), 0.0))
            if not math.isfinite(rho) or abs(rho) > 1.0:
                return RateUncertaintyResult(
                    relative_uncertainty=None,
                    var_ln_rate=None,
                    method="refused",
                    reason=f"invalid_correlation:{(ni, nj)}",
                )
            cov[i][j] = rho * sigma[i] * sigma[j]

    var_ln = sum(cov[i][j] for i in range(n) for j in range(n))
    if var_ln < 0.0 and abs(var_ln) < 1e-15:
        var_ln = 0.0
    if var_ln < 0.0:
        return RateUncertaintyResult(
            relative_uncertainty=None,
            var_ln_rate=None,
            method="refused",
            reason="non_psd_covariance",
        )

    return RateUncertaintyResult(
        relative_uncertainty=math.sqrt(var_ln),
        var_ln_rate=var_ln,
        method="covariance_log",
        reason=None,
        density_contribution=density_contribution,
    )
