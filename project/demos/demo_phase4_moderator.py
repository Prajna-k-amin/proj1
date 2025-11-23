"""
Demo script for Phase 4: Moderator/Judge

This script demonstrates:
1. Creating a moderator
2. Moderating encrypted messages
3. Generating moderation reports
4. Verifying reports

Run with: python demos/demo_phase4_moderator.py
"""

import sys
from pathlib import Path

# Add project root to path if fbme is not installed
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase1_ca import CertificateAuthority
from fbme.phase2_sender import Sender
from fbme.phase4_moderator import Moderator, ModerationDecision
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend


def main():
    print("=" * 60)
    print("Phase 4 Demo: Moderator/Judge")
    print("=" * 60)
    print()
    
    # Step 1: Setup CA
    print("Step 1: Setting up Certificate Authority...")
    ca = CertificateAuthority()
    print("  [OK] CA initialized")
    print()
    
    # Step 2: Generate keys
    print("Step 2: Generating keys...")
    
    # Moderator key
    moderator_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    moderator_private_key_pem = moderator_private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    print("  [OK] Moderator key generated")
    
    # Sender and receiver keys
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
    
    receiver_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    receiver_public_key = receiver_private_key.public_key()
    receiver_public_key_pem = receiver_public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')
    print("  [OK] Sender and receiver keys generated")
    print()
    
    # Step 3: Create moderator
    print("Step 3: Creating moderator...")
    moderator = Moderator('judge', moderator_private_key_pem)
    print(f"  [OK] Moderator '{moderator.moderator_id}' created")
    print()
    
    # Step 4: Create sender and encrypt messages
    print("Step 4: Creating sender and encrypting messages...")
    sender = Sender('s1', sender_private_key_pem, {'r1': receiver_public_key_pem})
    
    messages = [
        "Hello! This is a normal message.",
        "Another regular message for moderation.",
        "X" * 15000,  # Large message that should be flagged
    ]
    
    encrypted_messages = []
    for i, message in enumerate(messages, 1):
        encrypted = sender.encrypt_message(message, 'r1', include_signature=True)
        encrypted_messages.append((message, encrypted))
        print(f"  [OK] Message {i} encrypted (size: {len(encrypted.ciphertext)} bytes)")
    print()
    
    # Step 5: Moderate messages
    print("Step 5: Moderating messages...")
    reports = []
    for i, (original, encrypted) in enumerate(encrypted_messages, 1):
        report = moderator.moderate_message(encrypted)
        reports.append(report)
        
        print(f"  Message {i}:")
        print(f"    Message ID: {report.message_id[:16]}...")
        print(f"    Sender: {report.sender_id}")
        print(f"    Receiver: {report.receiver_id}")
        print(f"    Decision: {report.decision.value.upper()}")
        print(f"    Reason: {report.reason}")
        print(f"    Timestamp: {report.timestamp}")
        print()
    
    # Step 6: Custom moderation decisions
    print("Step 6: Testing custom moderation decisions...")
    encrypted = sender.encrypt_message("Test message", 'r1')
    
    custom_report = moderator.moderate_message(
        encrypted,
        custom_decision=ModerationDecision.REJECTED,
        custom_reason="Violates content policy"
    )
    
    print(f"  Custom decision: {custom_report.decision.value.upper()}")
    print(f"  Reason: {custom_report.reason}")
    print()
    
    # Step 7: Verify reports
    print("Step 7: Verifying moderation reports...")
    for i, report in enumerate(reports, 1):
        is_valid = moderator.verify_report(report)
        status = "[OK] VALID" if is_valid else "[FAIL] INVALID"
        print(f"  Report {i}: {status}")
    print()
    
    # Step 8: Query moderation history
    print("Step 8: Querying moderation history...")
    all_reports = moderator.get_moderation_history()
    print(f"  Total reports: {len(all_reports)}")
    
    s1_reports = moderator.get_reports_for_sender('s1')
    print(f"  Reports for sender s1: {len(s1_reports)}")
    
    r1_reports = moderator.get_reports_for_receiver('r1')
    print(f"  Reports for receiver r1: {len(r1_reports)}")
    print()
    
    # Step 9: Test report tampering detection
    print("Step 9: Testing report tampering detection...")
    report = reports[0]
    original_signature = report.report_signature
    report.report_signature = b'fake_signature'
    
    is_valid = moderator.verify_report(report)
    print(f"  Tampered report verification: {'[FAIL] INVALID (correctly detected)' if not is_valid else '[FAIL] ERROR: Should be invalid'}")
    
    # Restore original
    report.report_signature = original_signature
    is_valid = moderator.verify_report(report)
    print(f"  Original report verification: {'[OK] VALID' if is_valid else '[FAIL] INVALID'}")
    print()
    
    # Step 10: Summary
    print("=" * 60)
    print("Summary:")
    print(f"  Moderator ID: {moderator.moderator_id}")
    print(f"  Messages moderated: {len(reports)}")
    print(f"  Approved: {sum(1 for r in reports if r.decision == ModerationDecision.APPROVED)}")
    print(f"  Flagged: {sum(1 for r in reports if r.decision == ModerationDecision.FLAGGED)}")
    print(f"  Rejected: {sum(1 for r in reports if r.decision == ModerationDecision.REJECTED)}")
    print("=" * 60)
    print()
    print("Phase 4 Demo completed successfully! [OK]")


if __name__ == '__main__':
    main()

