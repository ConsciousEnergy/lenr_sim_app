"""Structured falsifiers for every registered theory module.

Each record uses the workbench shape and adds observable, method, coverage
row, and citation. A module with no independent lab test states that
explicitly. Control roles stay labelled: null, baseline, shared mechanism.
"""
from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List, Optional

NO_INDEPENDENT_TEST = (
    "This module makes no independently testable laboratory prediction."
)


def _f(
    required_condition: str,
    prediction: str,
    contradicting_observation: str,
    *,
    observable: str,
    method: str,
    coverage_row_id: str,
    cite: Optional[str] = None,
    citation: Optional[str] = None,
) -> Dict[str, Any]:
    row: Dict[str, Any] = {
        "required_condition": required_condition,
        "prediction": prediction,
        "contradicting_observation": contradicting_observation,
        "observable": observable,
        "method": method,
        "coverage_row_id": coverage_row_id,
    }
    if cite:
        row["citation_key"] = cite
    if citation:
        row["citation"] = citation
    return row


def _none(coverage_row_id: str, reason: str) -> Dict[str, Any]:
    return {
        "required_condition": "none",
        "prediction": NO_INDEPENDENT_TEST,
        "contradicting_observation": reason,
        "observable": "none",
        "method": "computational_or_bookkeeping_only",
        "coverage_row_id": coverage_row_id,
        "no_independent_lab_prediction": True,
        "citation": "model assumption",
    }


FALSIFIERS: Dict[str, List[Dict[str, Any]]] = {
    "electron_screening": [
        _f(
            "Low-energy D+D yield versus beam energy in a deuterated metal",
            "Yield above the bare cross section, fitted by a host-dependent U_e",
            "Fitted U_e falls outside the cited host range beyond uncertainty, "
            "or no enhancement over the gas-target floor",
            observable="screening_potential_Ue",
            method="accelerator_yield_vs_energy",
            coverage_row_id="COV-SCREEN",
            cite="raiola2002",
        )
    ],
    "quantum_tunneling": [
        _f(
            "Standard Coulomb barrier and Gamow/WKB penetration",
            "Cross section follows S(E) exp(-2πη)/E inside the cited fit range",
            "Measured cross section inside 0.5–4900 keV departs from the model "
            "beyond combined uncertainty",
            observable="dd_cross_section",
            method="beam_target_or_thermal_upper_limit",
            coverage_row_id="COV-GAMOW",
            cite="gamow1928",
        )
    ],
    "null_recombination": [
        _f(
            "Same inputs without a nuclear mechanism (null control)",
            "Heat and artifacts remain explainable by chemistry or recombination",
            "Nuclear product ratios incompatible with the null chemistry control",
            observable="excess_power_W",
            method="unloaded_or_h2o_control",
            coverage_row_id="COV-CAL",
            citation="model assumption",
        )
    ],
    "takahashi_tsc": [
        _f(
            "Formation of the tetrahedral condensed cluster",
            "4D channel gives two alphas; He-4 per joule follows the D+D→He-4 account",
            "Heat or He-4 persists where TSC formation is shown to be suppressed, "
            "or the alpha spectrum contradicts a two-alpha channel",
            observable="he4_atoms_per_s",
            method="alpha_spectrometry_and_loading_scan",
            coverage_row_id="COV-TSC",
            cite="takahashi2016",
        )
    ],
    "hagelstein_phonon": [
        _f(
            "Non-zero phonon–nuclear coupling under phonon-frequency stimulation",
            "Nuclear energy fractionated into phonons, with little hard gamma",
            "Hard gamma spectrum matching conventional de-excitation with no "
            "phonon-coupling dependence",
            observable="gamma_spectrum",
            method="phonon_stimulation_plus_gamma_spectroscopy",
            coverage_row_id="COV-PHONON",
            cite="hagelstein2015",
        )
    ],
    "widom_larsen": [
        _f(
            "Mass-renormalization threshold met in the licensed regime",
            "Neutron-capture product pattern after the electron-capture entrance",
            "Product pattern follows D+D branching, or measured mass enhancement "
            "stays far below the threshold",
            observable="isotope_shifts",
            method="SIMS_or_ICPMS_plus_mass_measurement",
            coverage_row_id="COV-EC",
            cite="widomlarsen2006",
        )
    ],
    "miles_heat_helium": [
        _f(
            "Simultaneous excess heat and He-4 with retention accounted for",
            "About 2.63e11 He-4/s per watt for the 23.8 MeV account",
            "Ratio outside the 24±4 MeV band after retention and combined uncertainty",
            observable="he4_atoms_per_s",
            method="closed_cell_calorimetry_plus_mass_spectrometry",
            coverage_row_id="COV-HEHEAT",
            cite="miles1993",
        )
    ],
    "kasagi_radiant": [
        _f(
            "Radiant calorimetry on the cited NiCu multilayer with a nickel control",
            "Heat-only excess power of the cited scale; no helium assay in that publication",
            "The radiant heat signal is reproduced in the nickel control or absent "
            "at the stated sensitivity",
            observable="excess_power_W",
            method="radiant_calorimetry",
            coverage_row_id="COV-CAL",
            cite="kasagi2026",
        )
    ],
    "nae_model": [
        _f(
            "Viable NAE (nanocrack or void) plus fuel migration into the NAE",
            "Activity scales with effective NAE site density",
            "Material with demonstrably no viable NAE produces the same activity curve",
            observable="excess_power_W",
            method="materials_characterization_plus_calorimetry",
            coverage_row_id="COV-NAE",
            cite="storms2012",
        )
    ],
    "kim_bec": [
        _f(
            "Deuteron BEC conditions as specified by Kim",
            "Rate tied to condensate fraction; PRED-06 momentum narrowing",
            "Deuteron momentum remains thermal under the stated drive conditions",
            observable="deuteron_momentum_distribution",
            method="neutron_compton_scattering",
            coverage_row_id="COV-KIM",
            cite="kim2009",
        )
    ],
    "holmlid_udh": [
        _f(
            "Claimed ultra-dense H(0)/D(0) state under laser stimulation",
            "Distinct TOF particle signatures at the assumed density",
            "No such states at the assumed density under the cited method",
            observable="tof_particle_spectrum",
            method="laser_tof",
            coverage_row_id="COV-HOLMLID",
            cite="holmlid2015",
        )
    ],
    "iwamura_transmutation": [
        _f(
            "Prolonged active run with pre/post isotopic assay",
            "Pd isotope shifts relative to natural abundance",
            "No isotopic shifts beyond natural variation after the stated exposure",
            observable="isotope_shifts",
            method="SIMS_or_ICPMS",
            coverage_row_id="COV-IWAMURA",
            cite="iwamura2002",
        )
    ],
    "piantelli_ni_h": [
        _f(
            "Ni-H above the cited thermal activation threshold",
            "Excess heat under the cited Ni-H conditions",
            "No excess heat at the stated sensitivity above the activation threshold",
            observable="excess_power_W",
            method="ni_h_calorimetry",
            coverage_row_id="COV-PIANTELLI",
            cite="piantelli2012",
        )
    ],
    "letts_laser": [
        _f(
            "Dual-laser beat-frequency stimulation of a deuterated cathode",
            "Excess heat correlated with the cited beat condition",
            "Independent non-replication of the dual-laser heat signal",
            observable="excess_power_W",
            method="laser_stimulation_calorimetry",
            coverage_row_id="COV-LETTS",
            cite="guffey2016",
        )
    ],
    "vysotskii_ccs": [
        _f(
            "Claimed coherent correlated states in the host",
            "Rate enhancement tied to the CCS occupancy",
            "No dependence on the stated CCS condition at the predicted scale",
            observable="reaction_rate",
            method="host_condition_scan",
            coverage_row_id="COV-CCS",
            cite="vysotskii2009",
        )
    ],
    "swartz_nanor": [
        _f(
            "NANOR geometry with a stated electrode area",
            "Excess power scaling with the cited area term",
            "No area dependence, or power accounted for by input heating alone",
            observable="excess_power_W",
            method="calorimetry_with_area_recorded",
            coverage_row_id="COV-NANOR",
            cite="swartz2015",
        )
    ],
    "czerski_thermal_spike": [
        _f(
            "Driven beam in a deuterated metal with track thermalization",
            "Yield plateau of the cited thermal-spike class",
            "No yield plateau under the cited beam conditions",
            observable="dd_yield",
            method="accelerator_beam_on_metal_hydride",
            coverage_row_id="COV-CZERSKI",
            cite="czerski2024a",
        )
    ],
    "chubb_ion_band": [
        _f(
            "Ion-band occupation in the deuterated lattice",
            "Rate tied to the claimed band occupation",
            "No occupation-dependent rate at the predicted scale",
            observable="reaction_rate",
            method="loading_and_spectroscopic_occupation",
            coverage_row_id="COV-CHUBB",
            cite="chubb2004",
        )
    ],
    "liquid_phase_pd": [
        _none(
            "COV-LIQPD",
            "Liquid-phase Pd helpers are materials bookkeeping only in this train.",
        )
    ],
    "liquid_phase_ni": [
        _none(
            "COV-LIQNI",
            "Liquid-phase Ni helpers are materials bookkeeping only in this train.",
        )
    ],
    "casimir_confinement": [
        _f(
            "Gap and surface geometry of the Casimir cavity",
            "Force scales with the cited geometry; nuclear link is unsourced",
            "No dependence on gap or field at the predicted force scale",
            observable="casimir_force",
            method="force_measurement_vs_gap",
            coverage_row_id="COV-CASIMIR",
            cite="klimchitskaya2009",
        )
    ],
    "bubble_mhd_confinement": [
        _f(
            "Collapse compression and field estimates above the modeled threshold",
            "Confinement scales with collapse field; frequency-null if unused",
            "No field or compression dependence where the model requires it",
            observable="peak_field_v_m",
            method="collapse_imaging_or_field_probe",
            coverage_row_id="COV-MHD",
            citation="model assumption",
        )
    ],
    "coherent_qed": [
        _none(
            "COV-QED",
            "Scale and QED corrections are verified computationally, not as a lab claim.",
        )
    ],
    "phonon_coupling_legacy": [
        _f(
            "Legacy phonon-coupling wrapper of the MeV-transfer path",
            "Same gamma and heat-response pattern as the phonon family",
            "Hard gamma with no phonon-coupling dependence",
            observable="gamma_spectrum",
            method="phonon_stimulation_plus_gamma_spectroscopy",
            coverage_row_id="COV-PHONON",
            cite="hagelstein2012",
        )
    ],
    "non_equilibrium_thermo": [
        _f(
            "Driven non-equilibrium occupation away from thermal equilibrium",
            "Activity tied to the non-equilibrium drive",
            "Same activity with the drive removed under otherwise identical conditions",
            observable="excess_power_W",
            method="drive_on_drive_off_calorimetry",
            coverage_row_id="COV-NONQE",
            citation="model assumption",
        )
    ],
    "stellar_scaling_mhd": [
        _none(
            "COV-STELLAR",
            "Astrophysical MHD scaling is a context track, not a laboratory LENR claim.",
        )
    ],
    "matsumoto_enc": [
        _f(
            "Claimed electro-nuclear collapse products",
            "Product pattern of the cited ENC class",
            "No ENC product pattern at the stated detector sensitivity",
            observable="product_spectrum",
            method="nuclear_product_assay",
            coverage_row_id="COV-MATS",
            cite="matsumoto1992",
        )
    ],
    "shoulders_evo": [
        _f(
            "Claimed exotic vacuum objects under the cited drive",
            "Localized high-energy signatures of the EVO class",
            "No EVO signatures at the stated sensitivity",
            observable="localized_energy_deposit",
            method="microscopy_and_calorimetry",
            coverage_row_id="COV-EVO",
            cite="shoulders1991",
        )
    ],
    "schwinger_lattice": [
        _f(
            "Strong deuteration with small H2O admixture in D2O",
            "Heat sensitive to the H/D ratio (HD hypothesis)",
            "No H/D-ratio sensitivity where the HD channel should matter",
            observable="excess_power_W",
            method="hd_ratio_scan_calorimetry",
            coverage_row_id="COV-SCHWINGER",
            cite="schwinger_cold_fusion",
        )
    ],
    "santilli_icnf": [
        _f(
            "Claimed intermediate controlled nuclear fusion conditions",
            "Product and heat pattern of the cited ICNF class",
            "No ICNF product pattern at the stated sensitivity",
            observable="product_spectrum",
            method="nuclear_product_assay",
            coverage_row_id="COV-SANTILLI",
            cite="santilli2007",
        )
    ],
}

REGISTERED_THEORY_IDS = (
    "electron_screening",
    "coherent_qed",
    "nae_model",
    "bubble_mhd_confinement",
    "casimir_confinement",
    "quantum_tunneling",
    "takahashi_tsc",
    "hagelstein_phonon",
    "vysotskii_ccs",
    "swartz_nanor",
    "miles_heat_helium",
    "kasagi_radiant",
    "widom_larsen",
    "kim_bec",
    "holmlid_udh",
    "null_recombination",
    "matsumoto_enc",
    "shoulders_evo",
    "schwinger_lattice",
    "santilli_icnf",
    "liquid_phase_pd",
    "liquid_phase_ni",
    "chubb_ion_band",
    "piantelli_ni_h",
    "iwamura_transmutation",
    "letts_laser",
    "phonon_coupling_legacy",
    "non_equilibrium_thermo",
    "stellar_scaling_mhd",
    "czerski_thermal_spike",
)


def falsifiers_for(theory_id: str) -> List[Dict[str, Any]]:
    return deepcopy(FALSIFIERS.get(theory_id, []))


def falsification_texts(theory_id: str) -> List[str]:
    rows = FALSIFIERS.get(theory_id) or []
    texts = []
    for row in rows:
        if row.get("no_independent_lab_prediction"):
            texts.append(
                f"{NO_INDEPENDENT_TEST} {row['contradicting_observation']}"
            )
            continue
        texts.append(
            f"Invalid if {row['contradicting_observation']} "
            f"(requires {row['required_condition']})."
        )
    return texts
