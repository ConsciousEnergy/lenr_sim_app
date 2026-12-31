# Computational comparison table (v0.4.4-beta)

This table compares existing simulation engines on a fixed condition set:
Pd-D ambient, Pd-D warm, Ni-H, an unloaded control, and a copper control.

It is a model comparison. It is not a posterior, a laboratory measurement,
or a claim-tier change. `lenr_proved` stays false. `EQ-OPEN-*` stay OPEN.

## What is compared

- Rayleigh–Plesset and Keller–Miksis, counted as one hydrodynamics group
  with the collapse-extrema readout.
- Production-grid versus integrator-resolved collapse.
- Two-body thermal rate, channel identity, and rate-mode spread.
- Theory-pipeline contributions grouped by `THEORY_COMPOSITION_GROUPS`.
  Members of a group count once. `null_recombination` stays visible.
- Validation and scoring of those same pipeline contributions, counted as
  one assessment family. No ranking is the result.
- Consistency-calculator required rates, labelled conditional requirements.
- Langevin and EQPET paper-benchmark rows, without retuning.
- Frequency-null and H₂ versus D₂ gas-fill diagnostics.

`/api/unified/compare` and the development fitting router are not inputs.
One theory module, one group winner, or the combined enhancement is never
the result. Cap ties stay ties. Different kinds of watts stay different
quantities.

## Solver-switch withhold

The table consumes the #705 solver-switch stability record. When sampled
and resolved Rayleigh–Plesset Mach fall on different sides of 0.3, or the
resolved value is missing, unqualified comparisons that depend on that
branch stay visible as diagnostics. Those withheld values are not scored
or ranked as usable comparisons.

The copper control is unsupported. Palladium is not substituted.

## Surface

`GET /api/physics/computational-comparison` recomputes the table on the
current code.
