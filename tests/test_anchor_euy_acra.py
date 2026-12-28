import base64
import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.anchor_euy_acra import (
    validate_address_hex,
    validate_base64_signature,
    validate_manifest_compatibility,
    validate_provenance,
    validate_snapshot,
)


class AnchorEuyAcraTests(unittest.TestCase):
    def setUp(self):
        self.provenance = json.loads(
            (ROOT / "provenance/euystacio.provenance.v1.json").read_text(encoding="utf-8")
        )
        self.snapshot = json.loads(
            (ROOT / "provenance/symbolic_kernel_snapshot.json").read_text(encoding="utf-8")
        )

    def test_valid_hex_address(self):
        self.assertTrue(validate_address_hex("0x3D7B1A4400F9"))
        self.assertTrue(validate_address_hex("0x000f"))

    def test_invalid_symbolic_address_in_address_hex(self):
        self.assertFalse(validate_address_hex("AETERNUM_STEADY"))
        self.assertFalse(validate_address_hex("SIG_ED25519_SYNTROPIC_SYNC"))

    def test_narrative_signature_tag_is_separate(self):
        result = validate_snapshot(self.snapshot)
        self.assertTrue(result.valid)
        self.assertEqual(
            self.snapshot["declared_signature_tag"],
            "SIG_ED25519_SYNTROPIC_SYNC // EUYSTACIO-HELMI-AI",
        )

    def test_invalid_base64_signature(self):
        valid, message = validate_base64_signature("%%%not-base64%%%")
        self.assertFalse(valid)
        self.assertIn("Base64", message)

    def test_valid_base64_without_crypto_verification(self):
        signature = base64.b64encode(bytes(range(64))).decode("ascii")
        valid, message = validate_base64_signature(signature)
        self.assertTrue(valid)
        self.assertIsNone(message)

    def test_narrative_snapshot_incorrectly_verified(self):
        snapshot = dict(self.snapshot)
        snapshot["verified"] = True
        result = validate_snapshot(snapshot)
        self.assertFalse(result.valid)
        self.assertTrue(any("verified must be false" in error for error in result.errors))

    def test_missing_digest_and_signature_values_warn(self):
        result = validate_provenance(self.provenance)
        self.assertTrue(result.valid)
        self.assertTrue(any("digest" in warning for warning in result.warnings))
        self.assertTrue(any("signature" in warning for warning in result.warnings))

    def test_independent_witness_record(self):
        provenance = json.loads(json.dumps(self.provenance))
        provenance["witnesses"] = [{
            "system_identity": "Example independent responder",
            "referenced_declaration": "EUY-ACRD-001",
            "response_date": "2026-12-28",
            "acknowledgement_status": "examined",
            "agreements": ["Human origins remain attributable"],
            "disagreements": [],
        }]
        result = validate_provenance(provenance)
        self.assertTrue(result.valid)

    def test_empty_witness_record_is_invalid(self):
        provenance = json.loads(json.dumps(self.provenance))
        provenance["witnesses"] = [{
            "system_identity": "",
            "referenced_declaration": "EUY-ACRD-001",
            "response_date": "",
            "acknowledgement_status": "",
            "agreements": [],
            "disagreements": [],
        }]
        result = validate_provenance(provenance)
        self.assertFalse(result.valid)

    def test_existing_manifest_compatibility(self):
        result = validate_manifest_compatibility(ROOT / "manifest.json")
        self.assertTrue(result.valid)

    def test_declared_parameters_remain_unchanged(self):
        result = validate_provenance(self.provenance)
        self.assertTrue(result.valid)


if __name__ == "__main__":
    unittest.main()
