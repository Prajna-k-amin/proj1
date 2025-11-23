"""
Demo script for Phase 5: Proofs and Signatures

This script demonstrates:
1. Generating NIZK proofs for franking
2. Creating and verifying one-time signatures
3. Using forge algorithm for deniability

Run with: python demos/demo_phase5_proofs.py
"""

import sys
from pathlib import Path

# Add project root to path if fbme is not installed
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase5_proofs import (
    NIZKProver, OneTimeSignatureScheme, ForgeAlgorithm
)
import hashlib


def main():
    print("=" * 60)
    print("Phase 5 Demo: Proofs and Signatures")
    print("=" * 60)
    print()
    
    # Step 1: NIZK Proofs for Franking
    print("Step 1: Generating NIZK Proofs for Franking...")
    message = "This is a message that needs accountability proof"
    message_hash = hashlib.sha256(message.encode('utf-8')).digest()
    sender_id = 's1'
    receiver_id = 'r1'
    secret = b'secret_key_for_franking_123456789012345678901234'
    
    proof = NIZKProver.generate_franking_proof(
        message_hash, sender_id, receiver_id, secret
    )
    
    print(f"  [OK] NIZK proof generated")
    print(f"    Statement (first 16 bytes): {proof.statement[:16].hex()}...")
    print(f"    Commitment (first 16 bytes): {proof.commitment[:16].hex()}...")
    print(f"    Proof data (first 16 bytes): {proof.proof_data[:16].hex()}...")
    print()
    
    # Step 2: Verify NIZK Proof
    print("Step 2: Verifying NIZK Proof...")
    is_valid = NIZKProver.verify_franking_proof(
        proof, message_hash, sender_id, receiver_id
    )
    print(f"  [OK] Proof verification: {'VALID' if is_valid else 'INVALID'}")
    
    # Test with wrong parameters
    is_invalid = NIZKProver.verify_franking_proof(
        proof, message_hash, 's2', receiver_id  # Wrong sender
    )
    print(f"  [OK] Proof with wrong sender: {'INVALID (correctly rejected)' if not is_invalid else 'ERROR'}")
    print()
    
    # Step 3: One-Time Signatures
    print("Step 3: One-Time Signatures...")
    private_key, public_key = OneTimeSignatureScheme.generate_key_pair()
    print(f"  [OK] Key pair generated")
    print(f"    Private key (first 16 bytes): {private_key[:16].hex()}...")
    print(f"    Public key (first 16 bytes): {public_key[:16].hex()}...")
    print()
    
    # Sign messages
    messages = [
        "First message to sign",
        "Second message to sign",
        "Third message to sign"
    ]
    
    signatures = []
    for i, msg in enumerate(messages, 1):
        signature = OneTimeSignatureScheme.sign(
            msg.encode('utf-8'),
            private_key,
            f"sig{i}"
        )
        signatures.append((msg, signature))
        print(f"  [OK] Message {i} signed")
        print(f"    Signature ID: {signature.signature_id}")
        print(f"    Signature (first 16 bytes): {signature.signature[:16].hex()}...")
    print()
    
    # Step 4: Verify One-Time Signatures
    print("Step 4: Verifying One-Time Signatures...")
    for i, (msg, sig) in enumerate(signatures, 1):
        is_valid = OneTimeSignatureScheme.verify(sig, msg.encode('utf-8'))
        status = "VALID" if is_valid else "INVALID"
        print(f"  Signature {i}: {status}")
    
    # Test with wrong message
    wrong_msg = "Wrong message"
    is_invalid = OneTimeSignatureScheme.verify(signatures[0][1], wrong_msg.encode('utf-8'))
    print(f"  Signature with wrong message: {'INVALID (correctly rejected)' if not is_invalid else 'ERROR'}")
    print()
    
    # Step 5: Forge Algorithm for Deniability
    print("Step 5: Forge Algorithm for Deniability...")
    message_to_forge = "Message that could be forged"
    public_key_for_forge = b'public_key_for_forging_123456789012345678901234'
    signature_id = "forged_sig"
    
    forged_sig = ForgeAlgorithm.forge_signature(
        message_to_forge.encode('utf-8'),
        public_key_for_forge,
        signature_id
    )
    
    print(f"  [OK] Signature forged")
    print(f"    Message: {message_to_forge}")
    print(f"    Signature ID: {forged_sig.signature_id}")
    print(f"    Signature (first 16 bytes): {forged_sig.signature[:16].hex()}...")
    print()
    
    # Check if signature can be forged
    can_forge = ForgeAlgorithm.can_forge(
        forged_sig,
        message_to_forge.encode('utf-8')
    )
    print(f"  [OK] Can be forged: {can_forge}")
    print(f"    (This provides deniability - users can claim signatures were forged)")
    print()
    
    # Step 6: Demonstrate serialization
    print("Step 6: Serializing proofs and signatures...")
    proof_dict = proof.to_dict()
    print(f"  [OK] NIZK proof serialized: {len(proof_dict)} keys")
    
    sig_dict = signatures[0][1].to_dict()
    print(f"  [OK] One-time signature serialized: {len(sig_dict)} keys")
    print()
    
    # Step 7: Summary
    print("=" * 60)
    print("Summary:")
    print(f"  NIZK proofs: Generated and verified")
    print(f"  One-time signatures: {len(signatures)} created and verified")
    print(f"  Forge algorithm: Demonstrated deniability")
    print("=" * 60)
    print()
    print("Phase 5 Demo completed successfully! [OK]")
    print()
    print("Note: These proofs and signatures provide:")
    print("  - Content accountability (franking) via NIZK proofs")
    print("  - Sender authenticity via one-time signatures")
    print("  - User deniability via forge algorithm")


if __name__ == '__main__':
    main()

