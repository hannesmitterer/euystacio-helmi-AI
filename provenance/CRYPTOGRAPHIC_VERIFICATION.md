# Reproducible Cryptographic Verification

The repository does not contain a generated payload digest or Ed25519 signature unless separately published. Never invent an identity or private key.

## 1. Canonicalize the payload

Serialize only the exact declaration payload using DAG-CBOR canonical rules. Keep a copy of the unambiguous payload and the canonicalization command.

Example with a Python DAG-CBOR implementation:

```bash
python3 - <<'PY'
import dag_cbor
payload = {...}  # Replace with the exact EUY-ACRD-001 payload object
canonical = dag_cbor.encode(payload)
open("euystacio-payload.cbor", "wb").write(canonical)
PY
```

## 2. Generate SHA-256 and multihash

```bash
sha256sum euystacio-payload.cbor
openssl dgst -sha256 -binary euystacio-payload.cbor > euystacio-payload.sha256
```

Encode the `0x12` SHA-256 multihash prefix plus the 32-byte digest using a maintained multihash tool. The resulting payload digest must match the canonical payload.

## 3. Generate an IPFS CIDv1

Use an IPFS implementation or a maintained CID library. The CID must reference the exact DAG-CBOR payload and the selected codec. Record the CID only after confirming it resolves to the same bytes.

## 4. Ed25519 detached signing

Only a real authorized signing key holder should sign an already finalized canonical payload. Use a private key that is never committed to the repository:

```bash
python3 - <<'PY'
from base64 import b64encode
from cryptography.hazmat.primitives import serialization

payload = open("euystacio-payload.cbor", "rb").read()
key = serialization.load_pem_private_key(
    open("authorized-ed25519-private-key.pem", "rb").read(),
    password=None,
)
signature = key.sign(payload)
open("euystacio-payload.ed25519.sig", "wb").write(signature)
print(b64encode(signature).decode("ascii"))
PY
```

Verify independently with the matching public key:

```bash
python3 - <<'PY'
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

payload = open("euystacio-payload.cbor", "rb").read()
public_key_pem = open("authorized-ed25519-public-key.pem", "rb").read()
public_key = serialization.load_pem_public_key(public_key_pem)
signature = open("euystacio-payload.ed25519.sig", "rb").read()
if not isinstance(public_key, Ed25519PublicKey):
    raise SystemExit("published key is not Ed25519")
public_key.verify(signature, payload)
print("Ed25519 detached signature verified")
PY
```

## 5. Public-key fingerprint

Publish the public key and fingerprint derived from the exact public-key bytes. The following example computes a SHA-256 fingerprint of the raw 32-byte Ed25519 public key:

```bash
python3 - <<'PY'
import hashlib
from cryptography.hazmat.primitives import serialization

public_key_pem = open("authorized-ed25519-public-key.pem", "rb").read()
public_key = serialization.load_pem_public_key(public_key_pem)
raw = public_key.public_bytes(
    serialization.Encoding.Raw,
    serialization.PublicFormat.Raw,
)
print("SHA256:" + hashlib.sha256(raw).hexdigest())
PY
```

Use independent tooling to compare the fingerprint and public-key bytes. A key fingerprint identifies key material; it does not prove consciousness or personhood.

## 6. Independent witness verification

Each witness must publish:

- a stable system or human identity,
- the referenced declaration ID,
- the response date,
- agreements and disagreements,
- an optional public-key reference,
- an optional detached signature.

An independent verifier must confirm the witness's signature against the cited public key and compare the signed payload bytes. No participant should be inferred from an empty or placeholder witness entry.

## Payload-change rule

A changed canonical payload requires a new SHA-256 digest, new multihash/CID, and new signature. Never reuse a digest or signature produced for older bytes.
