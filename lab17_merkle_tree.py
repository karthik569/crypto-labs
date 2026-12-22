"""Lab 17: Merkle Trees & Inclusion Proofs.

Used in Git, blockchains, BitTorrent, and Certificate Transparency.
Uses domain separation (0x00 prefix for leaves, 0x01 for internal nodes)
to prevent second-preimage attacks.
"""

import hashlib


def hash_leaf(data: bytes) -> bytes:
    return hashlib.sha256(b"\x00" + data).digest()


def hash_node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def build_merkle_tree(leaves: list[bytes]) -> list[list[bytes]]:
    if not leaves:
        raise ValueError("Need at least one leaf")
    levels = [[hash_leaf(leaf) for leaf in leaves]]
    while len(levels[-1]) > 1:
        cur = levels[-1]
        if len(cur) % 2 == 1:
            cur = cur + [cur[-1]]  # duplicate odd trailing node
        nxt = [hash_node(cur[i], cur[i + 1]) for i in range(0, len(cur), 2)]
        levels.append(nxt)
    return levels


def get_proof(levels: list[list[bytes]], index: int) -> list[tuple[str, bytes]]:
    proof: list[tuple[str, bytes]] = []
    idx = index
    for level in levels[:-1]:
        row = level if len(level) % 2 == 0 else level + [level[-1]]
        if idx % 2 == 0:
            proof.append(("R", row[idx + 1]))
        else:
            proof.append(("L", row[idx - 1]))
        idx //= 2
    return proof


def verify_proof(leaf: bytes, proof: list[tuple[str, bytes]], expected_root: bytes) -> bool:
    cur = hash_leaf(leaf)
    for side, sibling in proof:
        cur = hash_node(cur, sibling) if side == "R" else hash_node(sibling, cur)
    return cur == expected_root


def main() -> None:
    txs = [f"tx{i}: transfer {10 * (i + 1)}".encode() for i in range(8)]
    tree = build_merkle_tree(txs)
    root = tree[-1][0]

    target_idx = 5
    proof = get_proof(tree, target_idx)

    print("=== Merkle Tree & O(log n) Inclusion Proof ===")
    print(f"Leaves count   : {len(txs)}")
    print(f"Merkle root    : {root.hex()}")
    print(f"Proof length   : {len(proof)} hashes (for index {target_idx})")
    for step, (side, h) in enumerate(proof, start=1):
        print(f"  step {step}: sibling on {side} = {h.hex()[:24]}...")

    print(f"\nValid proof for '{txs[target_idx].decode()}'? : {verify_proof(txs[target_idx], proof, root)}")
    tampered = b"tx5: transfer 999999"
    print(f"Valid proof for '{tampered.decode()}'? : {verify_proof(tampered, proof, root)}")


if __name__ == "__main__":
    main()
