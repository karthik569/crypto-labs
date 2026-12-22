"""Lab 19: Commit-Reveal Protocol (Fair Coin Flip Over the Internet).

Alice and Bob flip a coin without trusting each other:
1. Alice commits to SHA-256(choice || ':' || random_nonce) and sends the hash.
2. Bob picks his guess AFTER receiving the commitment (he cannot learn Alice's choice).
3. Alice reveals (choice, nonce); Bob verifies the hash matches the commitment.
   If Alice tries to change her choice after seeing Bob's guess, verification fails.
"""

import hashlib
import hmac
import secrets


def commit(choice: str) -> tuple[str, str]:
    nonce = secrets.token_hex(32)
    digest = hashlib.sha256(f"{choice}:{nonce}".encode()).hexdigest()
    return digest, nonce


def verify_commitment(commitment: str, choice: str, nonce: str) -> bool:
    recomputed = hashlib.sha256(f"{choice}:{nonce}".encode()).hexdigest()
    return hmac.compare_digest(commitment, recomputed)


def main() -> None:
    alice_choice = secrets.choice(["heads", "tails"])
    commitment, nonce = commit(alice_choice)

    print("=== Cryptographic Commit-Reveal (Fair Coin Flip) ===")
    print(f"1. Alice sends commitment : {commitment}")

    bob_guess = secrets.choice(["heads", "tails"])
    print(f"2. Bob guesses            : {bob_guess}")

    print(f"3. Alice reveals          : choice='{alice_choice}', nonce={nonce[:16]}...")
    valid = verify_commitment(commitment, alice_choice, nonce)
    print(f"   Commitment valid?      : {valid}")
    outcome = "Bob wins!" if bob_guess == alice_choice else "Alice wins!"
    print(f"   Result                 : {outcome}")

    fake_choice = "tails" if alice_choice == "heads" else "heads"
    print(f"\n4. What if Alice lied and revealed '{fake_choice}' instead?")
    print(f"   Commitment valid?      : {verify_commitment(commitment, fake_choice, nonce)}  (cheating caught!)")


if __name__ == "__main__":
    main()
