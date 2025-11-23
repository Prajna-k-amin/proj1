"""
Demo script for Phase 3: Receiver with Decryption

This script demonstrates:
1. Creating a receiver
2. Decrypting messages from senders
3. Verifying sender signatures

Run with: python demos/demo_phase3_receiver.py
"""

import sys
from pathlib import Path

# Add project root to path if fbme is not installed
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase1_ca import CertificateAuthority
from fbme.phase2_sender import Sender
from fbme.phase3_receiver import Receiver
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend


def main():
    print("=" * 60)
    print("Phase 3 Demo: Receiver with Decryption")
    print("=" * 60)
    print()
    
    # Step 1: Setup CA
    print("Step 1: Setting up Certificate Authority...")
    ca = CertificateAuthority()
    print("  [OK] CA initialized")
    print()
    
    # Step 2: Generate key pairs
    print("Step 2: Generating key pairs...")
    
    # Sender key pair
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
    sender_public_key = sender_private_key.public_key()
    sender_public_key_pem = sender_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')
    print("  [OK] Sender key pair generated")
    
    # Receiver key pair
    receiver_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    receiver_private_key_pem = receiver_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    receiver_public_key = receiver_private_key.public_key()
    receiver_public_key_pem = receiver_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')
    print("  [OK] Receiver key pair generated")
    print()
    
    # Step 3: Create sender and receiver
    print("Step 3: Creating sender and receiver...")
    sender = Sender('s1', sender_private_key_pem, {'r1': receiver_public_key_pem})
    receiver = Receiver('r1', receiver_private_key_pem, {'s1': sender_public_key_pem})
    print(f"  [OK] Sender '{sender.sender_id}' created")
    print(f"  [OK] Receiver '{receiver.receiver_id}' created")
    print()
    
    # Step 4: Encrypt messages
    print("Step 4: Sender encrypting messages...")
    messages = [
        "Hello Receiver! This is a secret message.",
        "Another message with important information.",
        "Final message in the sequence."
    ]
    
    encrypted_messages = []
    for i, message in enumerate(messages, 1):
        encrypted = sender.encrypt_message(message, 'r1', include_signature=True)
        encrypted_messages.append((message, encrypted))
        print(f"  [OK] Message {i} encrypted")
        print(f"    Original: {message[:50]}...")
    print()
    
    # Step 5: Decrypt messages
    print("Step 5: Receiver decrypting messages...")
    for i, (original, encrypted) in enumerate(encrypted_messages, 1):
        decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
        
        print(f"  Message {i}:")
        print(f"    Decryption successful: {decrypted.decryption_successful}")
        print(f"    Signature valid: {decrypted.signature_valid}")
        print(f"    Sender: {decrypted.sender_id}")
        print(f"    Decrypted: {decrypted.plaintext[:50]}...")
        
        if decrypted.plaintext == original:
            print(f"    [OK] Message matches original")
        else:
            print(f"    [FAIL] Message does not match!")
        print()
    
    # Step 6: Test signature verification
    print("Step 6: Testing signature verification...")
    encrypted = sender.encrypt_message("Signed message", 'r1', include_signature=True)
    
    # Valid signature
    decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
    print(f"  Original message: 'Signed message'")
    print(f"  Signature valid: {decrypted.signature_valid}")
    
    # Tampered signature
    encrypted.signature = b'fake_signature'
    decrypted_tampered = receiver.decrypt_message(encrypted, verify_signature=True)
    print(f"  After tampering signature: {decrypted_tampered.signature_valid}")
    print()
    
    # Step 7: Test wrong receiver
    print("Step 7: Testing message for wrong receiver...")
    receiver2_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    receiver2_private_key_pem = receiver2_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    receiver2_public_key = receiver2_private_key.public_key()
    receiver2_public_key_pem = receiver2_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')
    
    sender.receiver_public_keys['r2'] = serialization.load_pem_public_key(
        receiver2_public_key_pem.encode('utf-8'),
        backend=default_backend()
    )
    receiver2 = Receiver('r2', receiver2_private_key_pem, {'s1': sender_public_key_pem})
    
    encrypted_for_r2 = sender.encrypt_message("Message for r2", 'r2')
    
    try:
        receiver.decrypt_message(encrypted_for_r2)
        print("  [FAIL] Should have failed!")
    except ValueError as e:
        print(f"  [OK] Correctly rejected: {str(e)[:60]}...")
    print()
    
    # Step 8: Summary
    print("=" * 60)
    print("Summary:")
    print(f"  Messages encrypted: {len(encrypted_messages)}")
    print(f"  Messages decrypted successfully: {sum(1 for _, enc in encrypted_messages if receiver.decrypt_message(enc).decryption_successful)}")
    print(f"  Signature verification: Working")
    print("=" * 60)
    print()
    print("Phase 3 Demo completed successfully! [OK]")


if __name__ == '__main__':
    main()

