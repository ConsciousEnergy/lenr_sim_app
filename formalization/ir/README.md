# Equation Intermediate Representation (IR)

Machine-checkable front-end for paper ↔ code ↔ Lean ↔ Wolfram.

## Layout

- `equations/*.yaml` — one file per equation ID (or a tightly related cluster).
- Schema fields: `id`, `latex`, `symbols`, `units`, `tag`, `paper_ref`, `code_refs`, `citation_keys`, `lean_target`, `lean_decls`, `adopted_value` (optional), `code_symbols` (optional numeric bindings), `family`, `fidelity_class` (`E1`–`E4`), `model_spec`, `notes`.
- `model_spec` records the equation, symbols, SI units, valid domain, inputs with provenance class, outputs with units, assumptions, free or fitted parameters, Lean declaration, Python symbols, and a dimensional rule whose output unit must follow from the inputs.
- `boundary/*.json` with schema `lenr-equivalence-table-v1` are shared E1–E3 tables. `check_ir.py` requires every E1–E3 row to appear in one table, and each table to include zero, edge, undefined, and negative rows.
- `lean_decls` is a nonempty list of fully qualified Lean names that must exist in `lean_target`. `THM` rows must include a `theorem` or `lemma`.
- Theory modules with no IR row of their own, and comparison models kept outside the rate product, are listed in `declared_gaps/catalog.yaml`. Most of those entries are `E4`.

## Commands

```bash
# From repo root
python formalization/scripts/check_ir.py
python formalization/scripts/check_model_specs.py
python formalization/scripts/check_equivalence_tables.py
python formalization/scripts/gen_equivalence_boundary.py --check
python formalization/scripts/diff_code_literals.py
# check_model_specs.py and check_equivalence_tables.py use PyYAML when it is
# installed and the stdlib IR loader otherwise.
```

Exit code 0 = every IR row has a resolvable Lean module, declared `lean_decls`, valid code refs, and a taxonomy entry; every Lean module is imported by `LenrFormal.lean`; every `EQ-*` literal in `open_questions.py`, `open_question_details.py`, and `decision_oracle.py` resolves to IR or taxonomy. Non-zero lists gaps.

## Backends

| Backend | Role |
|---------|------|
| Lean `lake build` | Symbolic / proof gate for `THM` |
| Wolfram log | Numeric oracle (`PHYSICS_EQUATION_VERIFICATION.md`) |
| Pytest science gates | Empirical falsifiers |
