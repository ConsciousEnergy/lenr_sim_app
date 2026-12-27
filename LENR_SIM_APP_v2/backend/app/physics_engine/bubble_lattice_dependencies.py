"""Which Unified Theory controls the bubble-lattice path actually uses.

A flat response is labelled inactive here because the current calculation does
not read the field. This module does not add a coupling just to animate a
slider. Grain size and roughness may remain sample metadata. Theory Testbed
roughness-to-gap mapping is a separate assumption.
"""

from __future__ import annotations

from typing import Any, Dict


def bubble_lattice_model_dependencies() -> Dict[str, Any]:
    return {
        "path": "bubble_lattice",
        "model_id": "bubble_lattice_legacy",
        "note": (
            "Used-by labels describe this bubble-lattice path. A parameter that "
            "does not change the serialized result at the tested points is "
            "unused here. That says nothing about the physical effect of the "
            "parameter in a laboratory."
        ),
        "controls": {
            "initial_bubble_radius": {
                "used_by": ["collapse_solver", "peak_conditions"],
                "status": "used",
                "flat_reason": None,
            },
            "driving_pressure": {
                "used_by": ["collapse_solver", "peak_conditions", "reaction_rate"],
                "status": "used",
                "flat_reason": None,
            },
            "frequency": {
                "used_by": ["collapse_solver", "simulated_duration"],
                "status": "used",
                "flat_reason": None,
            },
            "loading_ratio": {
                "used_by": ["enhancement_breakdown", "reaction_identity"],
                "status": "used",
                "flat_reason": None,
            },
            "defect_density": {
                "used_by": [],
                "status": "unused",
                "flat_reason": "inactive",
                "note": (
                    "Stored on LatticeParameters and not read by the current "
                    "bubble-lattice calculation. The slider does not create "
                    "additional active sites on this path."
                ),
            },
            "grain_size": {
                "used_by": ["sample_metadata"],
                "status": "unused",
                "flat_reason": "inactive",
                "note": (
                    "Accepted as sample metadata. LatticeParameters has no "
                    "grain_size field, so the bubble-lattice JSON stays unchanged."
                ),
            },
            "surface_roughness": {
                "used_by": ["sample_metadata"],
                "status": "unused",
                "flat_reason": "inactive",
                "note": (
                    "Stored on LatticeParameters and not read by the current "
                    "bubble-lattice calculation. Theory Testbed maps roughness "
                    "to gap and crack width; that mapping is a Testbed assumption."
                ),
            },
            "num_cycles": {
                "used_by": ["observation_window", "simulated_duration", "selected_peak"],
                "status": "used",
                "flat_reason": None,
                "note": (
                    "Cycle count sets the observation window. The selected "
                    "global peak can change with the window."
                ),
            },
            "solvent_type": {
                "used_by": [
                    "pressure_fields",
                    "electrolyte_diagnostics",
                    "observables_bridge",
                ],
                "status": "partial",
                "flat_reason": None,
                "note": (
                    "A solvent tag alone is not an isotope comparison. Show the "
                    "fluid-property table actually used, its temperature, and source."
                ),
            },
            "electrolyte_chemistry": {
                "used_by": ["electrolyte_multiplier", "headline_enhancement"],
                "status": "used",
                "flat_reason": None,
            },
        },
    }
