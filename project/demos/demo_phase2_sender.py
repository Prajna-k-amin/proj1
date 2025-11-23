"""
Demo script for Phase 2: Sender with RR-KDPKE Encryption

This script demonstrates:
1. Creating a sender with receiver public keys
2. Encrypting messages for specific receivers
3. Message serialization

Run with: python demos/demo_phase2_sender.py
"""

import sys
from pathlib import Path

# Add project root to path if fbme is not installed
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase1_ca import CertificateAuthority
from fbme.phase2_sender import Sender
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend


def main():
    print("=" * 60)
    print("Phase 2 Demo: Sender with RR-KDPKE Encryption")
    print("=" * 60)
    print()
    
    # Step 1: Setup CA and issue certificates
    print("Step 1: Setting up Certificate Authority...")
    ca = CertificateAuthority()
    
    # Issue certificates for receivers
    print("  Issuing certificates for receivers...")
    receiver_certs = {}
    for i in range(1, 4):
        receiver_id = f'r{i}'
        cert = ca.issue_certificate(receiver_id, 'receiver')
        receiver_certs[receiver_id] = cert.public_key_pem
        print(f"  [OK] Certificate issued for Receiver {receiver_id}")
    
    # Issue certificate for sender
    print("  Issuing certificate for sender...")
    sender_cert = ca.issue_certificate('s1', 'sender')
    print(f"  [OK] Certificate issued for Sender s1")
    print()
    
    # Step 2: Generate sender's private key
    print("Step 2: Generating sender's private key...")
    sender_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    sender_private_key_pem = sender_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    print("  [OK] Sender private key generated")
    print()
    
    # Step 3: Create sender
    print("Step 3: Creating sender...")
    sender = Sender('s1', sender_private_key_pem, receiver_certs)
    print(f"  [OK] Sender '{sender.sender_id}' created")
    print(f"  [OK] Sender knows {len(sender.receiver_public_keys)} receivers")
    print()
    
    # Step 4: Encrypt messages for different receivers
    print("Step 4: Encrypting messages for receivers...")
    messages = [
        ("Hello Receiver 1! This is a secret message.", 'r1'),
        ("Hello Receiver 2! Another secret message.", 'r2'),
        ("Hello Receiver 3! Yet another secret message.", 'r3'),
    ]
    
    encrypted_messages = []
    for message_text, receiver_id in messages:
        encrypted = sender.encrypt_message(message_text, receiver_id)
        encrypted_messages.append((message_text, encrypted))
        print(f"  [OK] Encrypted message for {receiver_id}")
        print(f"    Original: {message_text[:40]}...")
        print(f"    Ciphertext length: {len(encrypted.ciphertext)} bytes")
        print(f"    Has signature: {len(encrypted.signature) > 0}")
    print()
    
    # Step 5: Demonstrate serialization
    print("Step 5: Serializing encrypted messages...")
    for original, encrypted in encrypted_messages:
        encrypted_dict = encrypted.to_dict()
        print(f"  [OK] Serialized message for {encrypted.receiver_id}")
        print(f"    Keys in dict: {list(encrypted_dict.keys())}")
        
        # Deserialize
        encrypted_restored = encrypted.from_dict(encrypted_dict)
        assert encrypted_restored.ciphertext == encrypted.ciphertext
        print(f"    [OK] Deserialization successful")
    print()
    
    # Step 6: Show encryption properties
    print("Step 6: Demonstrating encryption properties...")
    same_message = "Same message encrypted twice"
    encrypted1 = sender.encrypt_message(same_message, 'r1')
    encrypted2 = sender.encrypt_message(same_message, 'r1')
    
    print(f"  Message: '{same_message}'")
    print(f"  First encryption ciphertext (first 32 bytes): {encrypted1.ciphertext[:32].hex()}")
    print(f"  Second encryption ciphertext (first 32 bytes): {encrypted2.ciphertext[:32].hex()}")
    print(f"  [OK] Different ciphertexts (due to random IV/key) - {encrypted1.ciphertext != encrypted2.ciphertext}")
    print()
    
    # Step 7: Summary
    print("=" * 60)
    print("Summary:")
    print(f"  Sender ID: {sender.sender_id}")
    print(f"  Receivers known: {len(sender.receiver_public_keys)}")
    print(f"  Messages encrypted: {len(encrypted_messages)}")
    print("=" * 60)
    print()
    print("Phase 2 Demo completed successfully! [OK]")
    print()
    print("Note: Encrypted messages are ready to be sent to the Cloud Server.")


if __name__ == '__main__':
    main()

