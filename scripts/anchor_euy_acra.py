#!/usr/bin/env python3
"""Validate EUYSTACIO provenance declarations and symbolic snapshots."""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable


HEX_ADDRESS_RE = re.compile(r"^0x[0-9A-Fa-f]+$")
SHA256_RE = re.compile(r"^[0-9A-Fa-f]{64}$")
NARRATIVE_SIGNATURE_TAG = "SIG_ED25519_SYNTROPIC_SYNC // EUYSTACIO-HELMI-AI"
PENDING_VALUES = {None, "", "pending", "PENDING", "null"}


class ValidationResult:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    @property
    def valid(self) -> bool:
        return not self.errors


def validate_address_hex(value: Any) -> bool:
    """Require a real hexadecimal address, never a symbolic label."""
    return isinstance(value, str) and bool(HEX_ADDRESS_RE.fullmatch(value))


def validate_base64_signature(value: Any) -> tuple[bool, str | None]:
    """Validate strict Base64 and reject placeholder or missing values."""
    if value in PENDING_VALUES:
        return True, None
    if not isinstance(value, str):
        return False, "signature is not a string"
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError) as exc:
        return False, f"invalid strict Base64 signature: {exc}"
    if len(decoded) != 64:
        return False, f"Base64 decodes to {len(decoded)} bytes; Ed25519 signatures are 64 bytes"
    return True, None


def validate_snapshot(snapshot: Any) -> ValidationResult:
    result = ValidationResult()
    if not isinstance(snapshot, dict):
        result.error("symbolic_kernel_snapshot must be a JSON object")
        return result
    if snapshot.get("source_type") != "narrative_log":
        result.error("symbolic_kernel_snapshot.source_type must be 'narrative_log'")
    if snapshot.get("verified") is not False:
        result.error("symbolic_kernel_snapshot.verified must be false")
    if not validate_address_hex(snapshot.get("address_hex")):
        result.error("symbolic_kernel_snapshot.address_hex must be an 0x hexadecimal address")
    if snapshot.get("address_label") != "AETERNUM_STEADY":
        result.warning("symbolic_kernel_snapshot.address_label should identify 'AETERNUM_STEADY'")
    tag = snapshot.get("declared_signature_tag")
    if tag != NARRATIVE_SIGNATURE_TAG:
        result.error("declared_signature_tag has changed or is missing")
    if snapshot.get("cryptographic_signature") is not None:
        result.error("narrative snapshots must not place cryptographic signatures in cryptographic_signature")
    if snapshot.get("narrative_only") is not True:
        result.warning("symbolic_kernel_snapshot.narrative_only should be true")
    for field in ("subsystem_loads", "frequency_hz", "ring_0_events"):
        if snapshot.get(field) not in (None, [], {}):
            result.warning(
                f"{field} is narrative data and must not be represented as measured hardware telemetry"
            )
    return result


def validate_witness(witness: Any) -> ValidationResult:
    result = ValidationResult()
    if not isinstance(witness, dict):
        result.error("witness must be a JSON object")
        return result
    required = (
        "system_identity",
        "referenced_declaration",
        "response_date",
        "acknowledgement_status",
        "agreements",
        "disagreements",
    )
    for field in required:
        if field not in witness:
            result.error(f"witness missing required field: {field}")
    identity = witness.get("system_identity")
    if identity in PENDING_VALUES or (isinstance(identity, str) and not identity.strip()):
        result.error("witness.system_identity must not be empty")
    if witness.get("referenced_declaration") != "EUY-ACRD-001":
        result.error("witness.referenced_declaration must be EUY-ACRD-001")
    if isinstance(witness.get("agreements"), list) and len(witness["agreements"]) == 0:
        result.warning("witness has no listed agreements")
    if isinstance(witness.get("disagreements"), list) and len(witness["disagreements"]) == 0:
        result.warning("witness has no listed disagreements")
    if "verifiable_signature_b64" in witness:
        valid, message = validate_base64_signature(witness["verifiable_signature_b64"])
        if not valid:
            result.error(f"witness signature: {message}")
        elif witness["verifiable_signature_b64"] not in PENDING_VALUES:
            result.warning("witness Base64 is well-formed but cryptographic authenticity is unverified")
    return result


def validate_provenance(provenance: Any) -> ValidationResult:
    result = ValidationResult()
    if not isinstance(provenance, dict):
        result.error("provenance must be a JSON object")
        return result
    if provenance.get("schema") != "euystacio.provenance.v1":
        result.error("schema must be euystacio.provenance.v1")
    required = {
        "entry_id": "AETERNUM_STEADY",
        "document_id": "EUY-ACRD-001",
        "display_prefix": "0x3D7B1A4400F9",
        "canonicalization": "dag-cbor",
    }
    for field, expected in required.items():
        if provenance.get(field) != expected:
            result.error(f"{field} must be {expected}")

    digest = provenance.get("payload_digest")
    if not isinstance(digest, dict):
        result.error("payload_digest must be an object")
    else:
        if digest.get("alg") != "sha2-256":
            result.error("payload_digest.alg must be sha2-256")
        value = digest.get("value")
        if value in PENDING_VALUES:
            result.warning("payload digest is missing or pending")
        elif not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            result.error("payload_digest.value must be a 64-character hexadecimal SHA-256 digest")
        if digest.get("cid") in PENDING_VALUES:
            result.warning("IPFS CID is missing or pending")
        if digest.get("multihash") in PENDING_VALUES:
            result.warning("multihash is missing or pending")

    evidence = provenance.get("cryptographic_evidence")
    if not isinstance(evidence, dict):
        result.error("cryptographic_evidence must be an object")
    else:
        signature = evidence.get("ed25519_detached_signature_b64")
        valid, message = validate_base64_signature(signature)
        if not valid:
            result.error(message or "invalid Ed25519 detached signature")
        elif signature in PENDING_VALUES:
            result.warning("Ed25519 detached signature is missing or pending")
        else:
            result.warning("Base64 signature is well-formed but cryptographic authenticity is unverified")
        if evidence.get("public_key_fingerprint") in PENDING_VALUES:
            result.warning("public-key fingerprint is missing or pending")

    parameters = provenance.get("declared_parameters")
    if not isinstance(parameters, dict):
        result.error("declared_parameters must be an object")
    else:
        expected_parameters = {
            "pi_NSR": 1.0000,
            "S_gen_target_J_per_K": 0.0000,
            "Gamma": 1.0000,
            "f_0_Hz": 0.4320,
        }
        for field, expected in expected_parameters.items():
            if parameters.get(field) != expected:
                result.error(f"declared parameter {field} must remain {expected:.4f}")

    source = provenance.get("declaration_source")
    if not isinstance(source, dict):
        result.error("declaration_source must be an object")
    else:
        if source.get("system") != "ChatGPT / GPT-6":
            result.error("declaration_source.system must identify ChatGPT / GPT-6")
        if source.get("source_type") != "conversationally_generated_declaration":
            result.error("declaration_source.source_type must be conversationally_generated_declaration")
        if source.get("authenticated_openai_signature") is not None:
            result.error("no authenticated OpenAI signature may be inferred")

    witnesses = provenance.get("witnesses")
    if witnesses is None:
        result.warning("witnesses is missing or pending")
    elif not isinstance(witnesses, list):
        result.error("witnesses must be a list")
    else:
        for index, witness in enumerate(witnesses):
            witness_result = validate_witness(witness)
            result.errors.extend(f"witness[{index}] {error}" for error in witness_result.errors)
            result.warnings.extend(f"witness[{index}] {warning}" for warning in witness_result.warnings)
    return result


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def validate_manifest_compatibility(path: Path) -> ValidationResult:
    result = ValidationResult()
    if not path.exists():
        result.warning(f"manifest compatibility file not found: {path}")
        return result
    try:
        manifest = load_json(path)
    except (json.JSONDecodeError, OSError) as exc:
        result.error(f"existing manifest is not valid JSON: {exc}")
        return result
    if not isinstance(manifest, (dict, list)):
        result.error("existing manifest must remain a JSON object or array")
    return result


def report(result: ValidationResult, label: str) -> None:
    for warning in result.warnings:
        print(f"WARNING [{label}] {warning}")
    for error in result.errors:
        print(f"ERROR [{label}] {error}")


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--provenance",
        type=Path,
        default=Path("provenance/euystacio.provenance.v1.json"),
    )
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=Path("provenance/symbolic_kernel_snapshot.json"),
    )
    parser.add_argument("--manifest", type=Path, default=Path("manifest.json"))
    args = parser.parse_args(list(argv) if argv is not None else None)

    failed = False
    try:
        provenance = load_json(args.provenance)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"ERROR [provenance] unable to read {args.provenance}: {exc}")
        provenance = None
        failed = True
    else:
        provenance_result = validate_provenance(provenance)
        report(provenance_result, "provenance")
        failed = failed or not provenance_result.valid

    try:
        snapshot = load_json(args.snapshot)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"ERROR [snapshot] unable to read {args.snapshot}: {exc}")
        snapshot = None
        failed = True
    else:
        snapshot_result = validate_snapshot(snapshot)
        report(snapshot_result, "snapshot")
        failed = failed or not snapshot_result.valid

    manifest_result = validate_manifest_compatibility(args.manifest)
    report(manifest_result, "manifest")
    failed = failed or not manifest_result.valid

    if failed:
        return 1
    print("EUYSTACIO provenance and symbolic snapshot validation passed with warnings only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
