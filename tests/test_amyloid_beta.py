"""Amyloid beta-42 peer-review package integrity and metrics."""

from pathlib import Path

from symbolic_recursion.models.amyloid_beta import (
    AmyloidBeta42Model,
    load_full_circuit,
    package_inventory,
    verify_package_integrity,
)


def test_core_artifacts_hash_match():
    integrity = verify_package_integrity()
    assert integrity["checked"] >= 10
    assert integrity["all_core_match"] is True


def test_package_run_matches_analysis_summary():
    run = AmyloidBeta42Model().run(use_package=True)
    assert run["mode"] == "package_artifacts"
    assert run["status"] == "OK"
    assert run["energy_match"] is True
    assert run["tvd_match"] is True
    assert abs(run["state_energy"] - (-0.22082216731503188)) < 1e-6
    assert abs(run["tvd_samples_vs_statevector_bit_reversed"] - 0.028842526588408454) < 1e-9
    # Z2 / Z3 match sim_expectations.csv
    assert abs(run["z_expectations"][2] - 0.3088718917041089) < 1e-6
    assert abs(run["z_expectations"][3] - (-0.3088703297429688)) < 1e-6


def test_package_inventory_has_peer_review_assets():
    inv = package_inventory()
    assert inv["peer_review_pdf"] is True
    assert inv["peer_review_dashboard"] is True
    assert inv["charts"] >= 12
    assert inv["integrity"]["all_core_match"] is True


def test_full_circuit_included_and_not_truncated():
    circuit = load_full_circuit()
    assert len(circuit) > 30_000
    assert circuit.startswith("0:")
    model = AmyloidBeta42Model()
    # Full circuit lives ON the model object
    assert model.full_circuit == circuit
    assert model.circuit_moments == 674
    assert model.circuit_sha256.startswith("623e87ec870bddd0")
    assert len(model.full_circuit) == len(circuit)
    run = model.run(use_package=True)
    assert run["full_circuit"] == model.full_circuit
    assert run["circuit_embedded_in_model"] is True
    assert run["circuit"]["moments"] == 674
    assert run["circuit"]["sha256"].startswith("623e87ec870bddd0")
    # Embedded module matches package file
    from symbolic_recursion.models.amyloid_beta_circuit_data import FULL_CIRCUIT

    assert FULL_CIRCUIT == model.full_circuit
