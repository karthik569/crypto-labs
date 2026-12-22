"""Lab 9: JWT (JSON Web Token) Signing, Decoding & Common Attacks.

Demonstrates:
1. Building and verifying a standard HS256 JWT using Python stdlib only.
2. Why JWT payloads are NOT secret (just Base64URL-encoded JSON).
3. Rejecting both payload tampering (user -> admin) and the classic alg="none" attack.
"""

import base64
import hashlib
import hmac
import json
import secrets


def b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64url_decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def sign_jwt_hs256(payload: dict, secret: bytes) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h_b64 = b64url_encode(json.dumps(header, separators=(",", ":")).encode())
    p_b64 = b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(secret, signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{b64url_encode(sig)}"


def verify_jwt_hs256(token: str, secret: bytes) -> dict:
    parts = token.split(".")
    if len(parts) != 3:
        raise ValueError("Invalid JWT structure")
    h_b64, p_b64, s_b64 = parts

    # ALWAYS enforce the expected algorithm explicitly (blocks alg="none" & confusion attacks)
    header = json.loads(b64url_decode(h_b64))
    if header.get("alg") != "HS256":
        raise ValueError(f"Rejected unexpected alg: {header.get('alg')!r}")

    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    expected_sig = b64url_encode(hmac.new(secret, signing_input, hashlib.sha256).digest())
    if not hmac.compare_digest(s_b64, expected_sig):
        raise ValueError("Invalid signature")

    return json.loads(b64url_decode(p_b64))


def main() -> None:
    secret = secrets.token_bytes(32)
    payload = {"sub": "alice", "role": "user"}

    print("=== 1. Create & Inspect HS256 JWT ===")
    token = sign_jwt_hs256(payload, secret)
    print(f"JWT     : {token}")
    decoded_no_key = json.loads(b64url_decode(token.split(".")[1]))
    print(f"Payload (decoded WITHOUT secret key!): {decoded_no_key}")
    print(f"Verified claims: {verify_jwt_hs256(token, secret)}")

    print("\n=== 2. Tamper Attack (role: user -> admin) ===")
    h_b64, _, s_b64 = token.split(".")
    evil_payload = b64url_encode(json.dumps({"sub": "alice", "role": "admin"}).encode())
    tampered_token = f"{h_b64}.{evil_payload}.{s_b64}"
    try:
        verify_jwt_hs256(tampered_token, secret)
        print("ERROR: Tampered token accepted!")
    except ValueError as exc:
        print(f"Blocked : {exc}")

    print("\n=== 3. Classic alg='none' Forgery Attack ===")
    none_header = b64url_encode(json.dumps({"alg": "none", "typ": "JWT"}).encode())
    forged_none_token = f"{none_header}.{evil_payload}."
    try:
        verify_jwt_hs256(forged_none_token, secret)
        print("ERROR: alg=none token accepted!")
    except ValueError as exc:
        print(f"Blocked : {exc}")


if __name__ == "__main__":
    main()
