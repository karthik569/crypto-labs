"""Lab 22: SHA-256 Length Extension Attack vs. HMAC.

Demonstrates why naive MAC construction `SHA-256(secret || message)` is broken:
Given ONLY the tag and `len(secret)`, an attacker resumes SHA-256's internal
state and appends arbitrary data (e.g., `&admin=1`) to forge a valid tag
WITHOUT ever learning the secret!

Uses a compact pure-Python FIPS 180-4 SHA-256 compression function to resume
internal state directly. HMAC-SHA256 (Lab 4) is completely immune.
"""

import hashlib
import hmac
import secrets
import struct

# FIPS 180-4 round constants (first 32 bits of fractional parts of cube roots of first 64 primes)
K = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]


def _rotr(x: int, n: int) -> int:
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def sha256_padding(message_len_bytes: int) -> bytes:
    """MD-compliant padding for a message of `message_len_bytes` bytes."""
    bit_len = message_len_bytes * 8
    pad = b"\x80"
    pad += b"\x00" * ((56 - (message_len_bytes + 1) % 64) % 64)
    pad += struct.pack(">Q", bit_len)
    return pad


def sha256_compress(state: list[int], block: bytes) -> list[int]:
    w = list(struct.unpack(">16I", block))
    for i in range(16, 64):
        s0 = _rotr(w[i - 15], 7) ^ _rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)
        s1 = _rotr(w[i - 2], 17) ^ _rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)
        w.append((w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF)

    a, b, c, d, e, f, g, h = state
    for i in range(64):
        S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ ((~e & 0xFFFFFFFF) & g)
        t1 = (h + S1 + ch + K[i] + w[i]) & 0xFFFFFFFF
        S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & 0xFFFFFFFF
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & 0xFFFFFFFF, c, b, a, (t1 + t2) & 0xFFFFFFFF

    return [(x + y) & 0xFFFFFFFF for x, y in zip(state, (a, b, c, d, e, f, g, h))]


def length_extend_sha256(orig_tag_hex: str, orig_total_len: int, append_data: bytes) -> tuple[bytes, str]:
    """Forge SHA-256(prefix || orig_msg || glue_padding || append_data) without knowing prefix."""
    glue = sha256_padding(orig_total_len)
    new_total_len = orig_total_len + len(glue) + len(append_data)
    state = list(struct.unpack(">8I", bytes.fromhex(orig_tag_hex)))
    padded_ext = append_data + sha256_padding(new_total_len)
    for i in range(0, len(padded_ext), 64):
        state = sha256_compress(state, padded_ext[i : i + 64])
    forged_tag = struct.pack(">8I", *state).hex()
    return glue, forged_tag


def main() -> None:
    secret = secrets.token_bytes(16)  # Unknown to the attacker!
    orig_msg = b"user=alice&admin=0"
    extension = b"&admin=1"

    # Victim uses vulnerable naive MAC: SHA-256(secret || message)
    orig_tag = hashlib.sha256(secret + orig_msg).hexdigest()

    # Attacker ONLY knows orig_tag, orig_msg, len(secret)=16 (NOT secret itself!)
    glue, forged_tag = length_extend_sha256(orig_tag, len(secret) + len(orig_msg), extension)
    forged_msg = orig_msg + glue + extension

    # Victim checks forged_msg against real hashlib.sha256
    victim_recomputed = hashlib.sha256(secret + forged_msg).hexdigest()

    print("=== SHA-256 Length Extension Attack ===")
    print(f"Original message : {orig_msg.decode()}")
    print(f"Original tag     : {orig_tag}")
    print(f"Forged tag       : {forged_tag}")
    print(f"Victim computes  : {victim_recomputed}")
    print(f"Attack succeeded?: {forged_tag == victim_recomputed}  (WITHOUT knowing secret!)")

    # Compare with HMAC-SHA256 (immune!)
    hmac_orig = hmac.new(secret, orig_msg, hashlib.sha256).hexdigest()
    hmac_forged = hmac.new(secret, forged_msg, hashlib.sha256).hexdigest()
    print(f"\nHMAC-SHA256 immune? {hmac_orig != hmac_forged}  (use HMAC, never H(secret || msg)!)")


if __name__ == "__main__":
    main()
