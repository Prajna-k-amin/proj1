"""
Demo script for Phase 1: Certificate Authority

This script demonstrates:
1. Creating a Certificate Authority
2. Issuing certificates for Senders, Receivers, and Moderators
3. Verifying certificates
4. Retrieving certificates

Run with: python demos/demo_phase1_ca.py
"""

import sys
from pathlib import Path

# Add project root to path if fbme is not installed
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase1_ca import CertificateAuthority


def main():
    print("=" * 60)
    print("Phase 1 Demo: Certificate Authority (CA)")
    print("=" * 60)
    print()
    
    # Step 1: Initialize CA
    print("Step 1: Initializing Certificate Authority...")
    ca = CertificateAuthority()
    print("[OK] CA initialized successfully")
    print(f"  CA Public Key (first 50 chars): {ca.get_ca_public_key()[:50]}...")
    print()
    
    # Step 2: Issue certificates for senders
    print("Step 2: Issuing certificates for Senders...")
    sender_certs = []
    for i in range(1, 4):
        sender_id = f's{i}'
        cert = ca.issue_certificate(sender_id, 'sender')
        sender_certs.append(cert)
        print(f"[OK] Certificate issued for Sender {sender_id}")
        print(f"  Issued: {cert.issued_at}")
        print(f"  Expires: {cert.expires_at}")
    print()
    
    # Step 3: Issue certificates for receivers
    print("Step 3: Issuing certificates for Receivers...")
    receiver_certs = []
    for i in range(1, 4):
        receiver_id = f'r{i}'
        cert = ca.issue_certificate(receiver_id, 'receiver')
        receiver_certs.append(cert)
        print(f"[OK] Certificate issued for Receiver {receiver_id}")
    print()
    
    # Step 4: Issue certificate for moderator
    print("Step 4: Issuing certificate for Moderator...")
    moderator_cert = ca.issue_certificate('judge', 'moderator')
    print(f"[OK] Certificate issued for Moderator (judge)")
    print()
    
    # Step 5: Verify certificates
    print("Step 5: Verifying certificates...")
    all_certs = sender_certs + receiver_certs + [moderator_cert]
    for cert in all_certs:
        is_valid = ca.verify_certificate(cert)
        status = "[VALID]" if is_valid else "[INVALID]"
        print(f"  {status}: {cert.entity_type} {cert.entity_id}")
    print()
    
    # Step 6: Retrieve certificates
    print("Step 6: Retrieving certificates from CA...")
    retrieved_sender = ca.get_certificate('s1')
    retrieved_receiver = ca.get_certificate('r1')
    retrieved_moderator = ca.get_certificate('judge')
    
    print(f"[OK] Retrieved certificate for s1: {retrieved_sender is not None}")
    print(f"[OK] Retrieved certificate for r1: {retrieved_receiver is not None}")
    print(f"[OK] Retrieved certificate for judge: {retrieved_moderator is not None}")
    print()
    
    # Step 7: Summary
    print("=" * 60)
    print("Summary:")
    print(f"  Total certificates issued: {len(ca.certificates)}")
    print(f"  Senders: {len(sender_certs)}")
    print(f"  Receivers: {len(receiver_certs)}")
    print(f"  Moderators: 1")
    print("=" * 60)
    print()
    print("Phase 1 Demo completed successfully! [OK]")


if __name__ == '__main__':
    main()

