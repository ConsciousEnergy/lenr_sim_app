"""Replicated first- and total-order Sobol indices (Review 03 P1-07).

For f on the unit cube with independent inputs, each replicate draws a
scrambled Sobol design [A | B] of 2^m points in 2d dimensions and forms
AB_i = A with column i taken from B. With V = Var([f(A), f(B)]):

    S_i  = mean(f(B)·(f(AB_i) − f(A))) / V           (Saltelli et al. 2010, eq. b)
    ST_i = mean((f(A) − f(AB_i))²) / (2V)            (Jansen 1999)

Cost is 2^m·(d + 2) evaluations per replicate. Replicate r uses scramble seed
``seed + r``; the reported spread across replicates is the estimator's
sampling error, not a physical uncertainty. Indices are with respect to the
prior measure the unit cube is mapped through.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, Sequence

import numpy as np
from scipy.stats import qmc

ESTIMATORS = {"first_order": "saltelli2010", "total_order": "jansen1999"}


def _replicate(func: Callable[[np.ndarray], np.ndarray], n_dims: int, m: int, seed: int):
    design = qmc.Sobol(d=2 * n_dims, scramble=True, seed=seed).random_base2(m=m)
    a, b = design[:, :n_dims], design[:, n_dims:]
    f_a, f_b = np.asarray(func(a), dtype=float), np.asarray(func(b), dtype=float)
    f_ab = []
    for i in range(n_dims):
        ab = a.copy()
        ab[:, i] = b[:, i]
        f_ab.append(np.asarray(func(ab), dtype=float))
    return f_a, f_b, f_ab


def sobol_indices(
    func: Callable[[np.ndarray], np.ndarray],
    names: Sequence[str],
    *,
    n_base: int,
    n_replicates: int,
    seed: int,
) -> Dict[str, Any]:
    """Mean and spread of S_i and ST_i over ``n_replicates`` scrambled designs (RORO)."""
    n_dims = len(names)
    m = int(np.ceil(np.log2(max(int(n_base), 2))))
    report: Dict[str, Any] = {
        "estimators": dict(ESTIMATORS),
        "n_base": 2**m,
        "n_replicates": int(n_replicates),
        "evaluations": int(n_replicates) * 2**m * (n_dims + 2),
        "seed": int(seed),
        "scramble_seeds": [int(seed) + r for r in range(int(n_replicates))],
    }
    if n_dims == 0 or n_replicates < 1:
        return {**report, "status": "unavailable", "reason": "no_varied_inputs" if n_dims == 0 else "no_replicates"}
    first, total = [], []
    for r in range(int(n_replicates)):
        f_a, f_b, f_ab = _replicate(func, n_dims, m, int(seed) + r)
        outputs = np.concatenate([f_a, f_b, *f_ab])
        if not np.all(np.isfinite(outputs)):
            return {**report, "status": "unavailable", "reason": "non_finite_output",
                    "non_finite_evaluations": int(np.sum(~np.isfinite(outputs)))}
        variance = float(np.var(np.concatenate([f_a, f_b])))
        if variance <= 0.0:
            return {**report, "status": "unavailable", "reason": "zero_output_variance"}
        first.append([float(np.mean(f_b * (fi - f_a)) / variance) for fi in f_ab])
        total.append([float(0.5 * np.mean((f_a - fi) ** 2) / variance) for fi in f_ab])
    first_arr, total_arr = np.array(first), np.array(total)

    def _stats(arr: np.ndarray, i: int) -> Dict[str, float]:
        col = arr[:, i]
        return {"mean": float(col.mean()), "std": float(col.std(ddof=1)) if col.size > 1 else 0.0,
                "min": float(col.min()), "max": float(col.max())}

    indices = {
        name: {"first_order": _stats(first_arr, i), "total_order": _stats(total_arr, i)}
        for i, name in enumerate(names)
    }
    return {**report, "status": "computed", "indices": indices}


__all__ = ["ESTIMATORS", "sobol_indices"]
