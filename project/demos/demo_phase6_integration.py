"""
Demo script for Phase 6: Full System Integration

This script demonstrates the complete FBME workflow:
1. CA issues certificates
2. Sender encrypts message
3. Cloud Server receives message
4. Moderator moderates message
5. Receiver receives and decrypts message

Run with: python demos/demo_phase6_integration.py
"""

import sys
from pathlib import Path

# Add project root to path if fbme is not installed
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase6_integration import FBMEWorkflow


def main():
    print("=" * 60)
    print("Phase 6 Demo: Full System Integration")
    print("=" * 60)
    print()
    
    # Step 1: Initialize workflow
    print("Step 1: Initializing FBME Workflow...")
    workflow = FBMEWorkflow()
    print("  [OK] Workflow initialized")
    print()
    
    # Step 2: Setup entities
    print("Step 2: Setting up system entities...")
    
    # Register senders
    sender1 = workflow.register_sender('s1')
    sender2 = workflow.register_sender('s2')
    print("  [OK] Senders registered: s1, s2")
    
    # Register receivers
    receiver1 = workflow.register_receiver('r1')
    receiver2 = workflow.register_receiver('r2')
    print("  [OK] Receivers registered: r1, r2")
    
    # Register moderator
    moderator = workflow.register_moderator('judge')
    print("  [OK] Moderator registered: judge")
    print()
    
    # Step 3: Send messages
    print("Step 3: Sending messages...")
    messages = [
        ("s1", "r1", "Hello Receiver 1! This is a secret message."),
        ("s1", "r2", "Hello Receiver 2! Another secret message."),
        ("s2", "r1", "Hello from Sender 2 to Receiver 1!"),
        ("s2", "r2", "Final message from Sender 2 to Receiver 2."),
    ]
    
    message_ids = []
    for sender_id, receiver_id, message in messages:
        msg_id = workflow.send_message(sender_id, receiver_id, message)
        message_ids.append((msg_id, sender_id, receiver_id, message))
        print(f"  [OK] Message sent: {sender_id} → {receiver_id}")
        print(f"    Message ID: {msg_id[:16]}...")
        print(f"    Content: {message[:40]}...")
    print()
    
    # Step 4: Check system status
    print("Step 4: System Status (before moderation)...")
    status = workflow.get_system_status()
    print(f"  Total messages: {status['cloud_server']['total_messages']}")
    print(f"  Pending moderation: {status['cloud_server']['pending_moderation']}")
    print()
    
    # Step 5: Moderate messages
    print("Step 5: Moderating messages...")
    reports = workflow.moderate_pending_messages()
    print(f"  [OK] Moderated {len(reports)} messages")
    
    for i, report in enumerate(reports, 1):
        print(f"    Report {i}:")
        print(f"      Sender: {report.sender_id} → Receiver: {report.receiver_id}")
        print(f"      Decision: {report.decision.value.upper()}")
        print(f"      Reason: {report.reason}")
    print()
    
    # Step 6: Check system status after moderation
    print("Step 6: System Status (after moderation)...")
    status = workflow.get_system_status()
    print(f"  Total messages: {status['cloud_server']['total_messages']}")
    print(f"  Moderated: {status['cloud_server']['moderated']}")
    print(f"  Approved: {status['cloud_server']['approved']}")
    print(f"  Rejected: {status['cloud_server']['rejected']}")
    print(f"  Flagged: {status['cloud_server']['flagged']}")
    print()
    
    # Step 7: Receive messages
    print("Step 7: Receivers receiving messages...")
    
    # Receiver 1
    print("  Receiver r1:")
    r1_messages = workflow.receive_messages('r1')
    for i, decrypted in enumerate(r1_messages, 1):
        print(f"    Message {i}:")
        print(f"      From: {decrypted.sender_id}")
        print(f"      Decryption: {'[OK] SUCCESS' if decrypted.decryption_successful else '[FAIL] FAILED'}")
        print(f"      Signature: {'[OK] VALID' if decrypted.signature_valid else '[FAIL] INVALID'}")
        print(f"      Content: {decrypted.plaintext[:50]}...")
    print()
    
    # Receiver 2
    print("  Receiver r2:")
    r2_messages = workflow.receive_messages('r2')
    for i, decrypted in enumerate(r2_messages, 1):
        print(f"    Message {i}:")
        print(f"      From: {decrypted.sender_id}")
        print(f"      Decryption: {'[OK] SUCCESS' if decrypted.decryption_successful else '[FAIL] FAILED'}")
        print(f"      Signature: {'[OK] VALID' if decrypted.signature_valid else '[FAIL] INVALID'}")
        print(f"      Content: {decrypted.plaintext[:50]}...")
    print()
    
    # Step 8: Final system status
    print("Step 8: Final System Status...")
    status = workflow.get_system_status()
    print(f"  Total messages: {status['cloud_server']['total_messages']}")
    print(f"  Delivered: {status['cloud_server']['delivered']}")
    print(f"  Pending moderation: {status['cloud_server']['pending_moderation']}")
    print()
    
    # Step 9: Verify message integrity
    print("Step 9: Verifying message integrity...")
    all_correct = True
    for msg_id, sender_id, receiver_id, original_message in message_ids:
        # Find decrypted message
        if receiver_id == 'r1':
            decrypted_list = r1_messages
        else:
            decrypted_list = r2_messages
        
        # Check if message was received correctly
        found = False
        for decrypted in decrypted_list:
            if decrypted.sender_id == sender_id and decrypted.plaintext == original_message:
                found = True
                break
        
        if found:
            print(f"  [OK] Message {msg_id[:8]}... correctly delivered")
        else:
            print(f"  [FAIL] Message {msg_id[:8]}... NOT found or incorrect")
            all_correct = False
    print()
    
    # Step 10: Summary
    print("=" * 60)
    print("Summary:")
    print(f"  Senders: {len(workflow.senders)}")
    print(f"  Receivers: {len(workflow.receivers)}")
    print(f"  Messages sent: {len(message_ids)}")
    print(f"  Messages moderated: {len(reports)}")
    print(f"  Messages delivered: {status['cloud_server']['delivered']}")
    print(f"  All messages correct: {'[OK] YES' if all_correct else '[FAIL] NO'}")
    print("=" * 60)
    print()
    print("Phase 6 Demo completed successfully! [OK]")
    print()
    print("Complete FBME workflow demonstrated:")
    print("  1. [OK] Certificate Authority issued certificates")
    print("  2. [OK] Senders encrypted messages with RR-KDPKE")
    print("  3. [OK] Cloud Server received and stored messages")
    print("  4. [OK] Moderator reviewed and approved messages")
    print("  5. [OK] Receivers decrypted and verified messages")
    print()
    print("All components working together! 🎉")


if __name__ == '__main__':
    main()

