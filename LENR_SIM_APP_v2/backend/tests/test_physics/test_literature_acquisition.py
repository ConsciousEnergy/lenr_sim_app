"""Acquisition ledger, prospective rows, and measured screening observations."""

from __future__ import annotations

import hashlib

from app.data.citation_registry import citation_registry, unresolved_keys
from app.data.dataset_io import (
    curated_literature_corpus_records,
    datasets_root,
    literature_acquisition,
    literature_records,
    prospective_literature_records,
    screening_measured,
    screening_priors,
)
from app.data.field_provenance import validate_field_provenance
from app.data.holdout_split import holdout_null_residual_report, holdout_split_manifest

_QUEUE = (
    "doi_locator_12",
    "point_specific_uncertainty",
    "screening_hosts",
    "huang_fomitchev",
    "null_nonreplication",
)
_STATUSES = {"acquired", "unavailable", "rejected"}
_GAP_IDS = {
    "fleischmann-pons-mit-1989",
    "mckubre-sri-p13-p14-1992",
    "mckubre-high-loading-1998",
    "spawar-dpf-2009",
    "iwamura-sr-mo-2006",
    "brillouin-ni-h-2012",
    "clean-planet-ni-cu-2018",
    "chubb-lattice-tunneling-2004",
    "hagelstein-phonon-2010",
    "safire-plasma-2020",
    "deninno-tid-1995",
    "parkhomov-cd-wrapped-snm14-contested",
}


def test_acquisition_ledger_covers_the_ordered_queue() -> None:
    ledger = literature_acquisition()
    assert ledger["queue"] == list(_QUEUE)
    attempts = ledger["attempts"]
    assert attempts
    assert {row["status"] for row in attempts} <= _STATUSES
    assert all(row.get("reason") for row in attempts)
    counts = ledger["counts"]
    assert counts["n_attempts"] == len(attempts)
    assert counts["acquired"] == sum(row["status"] == "acquired" for row in attempts)
    assert counts["unavailable"] == sum(row["status"] == "unavailable" for row in attempts)
    assert counts["rejected"] == sum(row["status"] == "rejected" for row in attempts)
    groups = [row["queue_group"] for row in attempts]
    assert set(groups) == set(_QUEUE)
    # Queue order is preserved: later groups do not appear before earlier ones.
    order = {name: index for index, name in enumerate(_QUEUE)}
    assert groups == sorted(groups, key=order.get)
    covered = {row["target"].split(".")[0] for row in attempts if row["queue_group"] == "doi_locator_12"}
    assert _GAP_IDS <= covered


def test_recovered_dois_do_not_rewrite_catalog_heat() -> None:
    by_id = {row["literature_id"]: row for row in literature_records()}
    assert by_id["fleischmann-pons-mit-1989"]["doi"] == "10.1007/BF02627578"
    assert float(by_id["fleischmann-pons-mit-1989"]["excess_heat_watts"]) == 2.0
    assert by_id["brillouin-ni-h-2012"]["doi"] == "10.70923/001c.72246"
    assert float(by_id["brillouin-ni-h-2012"]["excess_heat_watts"]) == 8.0
    assert by_id["clean-planet-ni-cu-2018"].get("doi") in (None, "")
    assert float(by_id["clean-planet-ni-cu-2018"]["excess_heat_watts"]) == 50.0
    assert by_id["mckubre-sri-p13-p14-1992"]["citation_key"] == "mckubre2008"
    assert by_id["spawar-dpf-2009"]["experiment_type"] == "lenr"
    assert by_id["parkhomov-cd-wrapped-snm14-contested"]["results"]["observable"] == (
        "cd_ratio_and_multi_messenger"
    )
    assert float(by_id["deninno-tid-1995"]["sigma_Q_W"]) == 0.02
    assert float(by_id["berlinguette-arpa-e-2019"]["excess_heat_watts"]) == 0.0


def test_prospective_rows_stay_out_of_corpus_and_holdout() -> None:
    prospective = prospective_literature_records()
    ids = {row["literature_id"] for row in prospective}
    assert ids == {
        "huang-water-cavitation-2024",
        "fomitchev-ti-d-cavitation-2024",
        "guffey-dual-laser-2016",
    }
    corpus_ids = {row["literature_id"] for row in curated_literature_corpus_records()}
    baseline_ids = {row["literature_id"] for row in literature_records()}
    assert ids.isdisjoint(corpus_ids)
    assert ids.isdisjoint(baseline_ids)
    assert len(literature_records()) == 19
    assert len(curated_literature_corpus_records()) == 26
    detector = next(row for row in prospective if row["literature_id"] == "fomitchev-ti-d-cavitation-2024")
    assert detector["experiment_type"] == "detector"
    assert detector["excess_heat_watts"] is None
    huang = next(row for row in prospective if row["literature_id"] == "huang-water-cavitation-2024")
    assert huang["claim_tag"] == "contested"
    assert huang["results"]["miles_he4_claim"] is False
    assert float(huang["results"]["copx_max_vcs"]) == 4.26
    guffey = next(row for row in prospective if row["literature_id"] == "guffey-dual-laser-2016")
    assert guffey["claim_tag"] == "null"
    assert float(guffey["excess_heat_watts"]) == 0.0061
    assert float(guffey["sigma_Q_W"]) == 0.0216
    for row in prospective:
        validate_field_provenance(row)
    manifest = holdout_split_manifest()
    snapshot = datasets_root() / "literature_baselines.holdout_source.v1.json"
    assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == manifest["source_snapshot_sha256"]
    report = holdout_null_residual_report()
    assert report["verdict"] == "insufficient_holdout_data"
    assert report["n_computable"] == 0


def test_measured_screening_does_not_rewrite_engine_priors() -> None:
    priors = {row["material"]: row for row in screening_priors()["materials"]}
    assert float(priors["nickel"]["typical_eV"]) == 500.0
    assert float(priors["graphite"]["typical_eV"]) == 80.0
    assert float(priors["iridium"]["typical_eV"]) == 1000.0
    assert float(priors["lithium"]["typical_eV"]) == 300.0
    measured = screening_measured()["records"]
    nickel = [row for row in measured if row["host"] == "nickel"]
    assert {float(row["ue_ev"]) for row in nickel} == {450.0, 290.0}
    lithium = next(row for row in measured if row["host"] == "lithium")
    assert lithium["point_value_reported"] is False
    assert float(lithium["ue_upper_bound_ev"]) == 150.0
    assert all(row["host"] != "silicon_carbide" for row in measured)


def test_new_acquisition_keys_resolve() -> None:
    keys = {
        "huang2024",
        "fomitchevzamilov2024",
        "fomitchevzamilov2024a",
        "raiola2002b",
        "huke2008",
        "mit1989replication",
        "brillouin2012",
        "guffey2016",
    }
    assert keys <= set(citation_registry()["entries"])
    assert unresolved_keys(keys) == []
