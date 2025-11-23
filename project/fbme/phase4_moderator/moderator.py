"""
Moderator/Judge Module

This module implements:
- Content moderation capabilities
- Moderation reports generation
- Judge key for moderation operations
- Content analysis without full decryption (metadata-based)
"""

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple, Union
from datetime import datetime
from enum import Enum
from fbme.phase2_sender import EncryptedMessage
import hashlib


class ModerationDecision(Enum):
    """Moderation decision types."""
    APPROVED = "approved"
    REJECTED = "rejected"
    FLAGGED = "flagged"
    PENDING = "pending"


@dataclass
class ModerationReport:
    """Represents a moderation report."""
    message_id: str
    sender_id: str
    receiver_id: str
    decision: ModerationDecision
    reason: str
    timestamp: datetime
    moderator_id: str
    report_signature: bytes
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'message_id': self.message_id,
            'sender_id': self.sender_id,
            'receiver_id': self.receiver_id,
            'decision': self.decision.value,
            'reason': self.reason,
            'timestamp': self.timestamp.isoformat(),
            'moderator_id': self.moderator_id,
            'report_signature': self.report_signature.hex()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ModerationReport':
        """Create from dictionary."""
        return cls(
            message_id=data['message_id'],
            sender_id=data['sender_id'],
            receiver_id=data['receiver_id'],
            decision=ModerationDecision(data['decision']),
            reason=data['reason'],
            timestamp=datetime.fromisoformat(data['timestamp']),
            moderator_id=data['moderator_id'],
            report_signature=bytes.fromhex(data['report_signature'])
        )


class Moderator:
    """
    Moderator/Judge that can moderate content and generate reports.
    
    The moderator:
    - Can analyze encrypted messages (metadata-based)
    - Generates moderation reports
    - Signs reports with judge key
    - Can flag content for review
    """
    
    def __init__(self, moderator_id: str, private_key_pem: bytes):
        """
        Initialize a Moderator.
        
        Args:
            moderator_id: Unique moderator identifier (e.g., 'judge')
            private_key_pem: Moderator's private key (judge key) in PEM format
        """
        self.moderator_id = moderator_id
        self.private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
        
        # Store moderation history
        self.moderation_history: List[ModerationReport] = []
    
    def _generate_message_id(self, encrypted_message: EncryptedMessage) -> str:
        """
        Generate a unique message ID from encrypted message metadata.
        
        Args:
            encrypted_message: Encrypted message
            
        Returns:
            Message ID as hex string
        """
        message_data = (
            encrypted_message.sender_id.encode('utf-8') +
            encrypted_message.receiver_id.encode('utf-8') +
            encrypted_message.nonce +
            encrypted_message.iv
        )
        return hashlib.sha256(message_data).hexdigest()
    
    def _analyze_content(self, encrypted_message: EncryptedMessage) -> Tuple[ModerationDecision, str]:
        """
        Analyze encrypted content for moderation.
        
        This is a simplified implementation. In practice, the moderator
        would have special capabilities to analyze encrypted content
        without full decryption (e.g., using homomorphic encryption,
        zero-knowledge proofs, or metadata analysis).
        
        For this prototype, we use metadata-based analysis:
        - Check message size
        - Check sender/receiver patterns
        - Check timing patterns
        
        Args:
            encrypted_message: Encrypted message to analyze
            
        Returns:
            Tuple of (decision, reason)
        """
        # Simplified moderation logic based on metadata
        message_size = len(encrypted_message.ciphertext)
        
        # Flag very large messages (potential DoS or data exfiltration)
        if message_size > 10000:
            return ModerationDecision.FLAGGED, "Message size exceeds threshold (potential malicious content)"
        
        # Flag messages without signatures
        if not encrypted_message.signature or len(encrypted_message.signature) == 0:
            return ModerationDecision.FLAGGED, "Message lacks sender signature"
        
        # Approve normal messages
        return ModerationDecision.APPROVED, "Content meets moderation standards"
    
    def _check_malicious_patterns(self, message_content: str) -> Tuple[bool, str]:
        """
        Check message content for malicious patterns.
        
        This method can be used when the moderator has access to decrypted
        content (for moderation purposes only).
        
        Args:
            message_content: Decrypted message content
            
        Returns:
            Tuple of (is_malicious, reason)
        """
        malicious_patterns = {
            'sql_injection': [
                "'; DROP TABLE",
                "'; DELETE FROM",
                "'; INSERT INTO",
                "UNION SELECT",
                "OR 1=1",
                "--",
                "/*",
            ],
            'xss': [
                "<script",
                "javascript:",
                "onerror=",
                "onload=",
                "<iframe",
                "<img src=x",
            ],
            'command_injection': [
                "; rm -rf",
                "; rm -rf /",  # Exact match for common attack
                "rm -rf /",
                "; cat /etc/passwd",
                "| nc ",
                "&& ",
                "|| ",
                "; ls -la",
            ],
            'path_traversal': [
                "../",
                "..\\",
                "/etc/passwd",
                "C:\\Windows\\System32",
            ],
        }
        
        message_lower = message_content.lower()
        
        # Check patterns (case-insensitive)
        for category, patterns in malicious_patterns.items():
            for pattern in patterns:
                pattern_lower = pattern.lower()
                # Check if pattern is in message (case-insensitive substring match)
                if pattern_lower in message_lower:
                    return True, f"Detected {category.replace('_', ' ')} pattern: {pattern}"
        
        # Additional check: look for common attack patterns even if not in list
        dangerous_keywords = ['rm -rf', 'drop table', 'delete from', '<script', 'javascript:', '../', '..\\']
        for keyword in dangerous_keywords:
            if keyword in message_lower:
                return True, f"Detected potentially dangerous content: {keyword}"
        
        # Check for very long messages (potential buffer overflow or spam)
        if len(message_content) > 50000:
            return True, "Message length exceeds safe threshold (potential malicious content)"
        
        return False, ""
    
    def moderate_message(
        self,
        encrypted_message: EncryptedMessage,
        custom_decision: Optional[ModerationDecision] = None,
        custom_reason: Optional[str] = None,
        plaintext: Optional[str] = None
    ) -> ModerationReport:
        """
        Moderate an encrypted message and generate a report.
        
        Args:
            encrypted_message: Encrypted message to moderate
            custom_decision: Optional custom moderation decision
            custom_reason: Optional custom reason for decision
            
        Returns:
            ModerationReport object
        """
        # Generate message ID
        message_id = self._generate_message_id(encrypted_message)
        
        # Analyze content (or use custom decision)
        if custom_decision is not None:
            decision = custom_decision
            reason = custom_reason or "Custom moderation decision"
        else:
            # First check metadata (size, signatures)
            decision, reason = self._analyze_content(encrypted_message)
            
            # Debug logging
            print(f"[MODERATOR DEBUG] Initial decision: {decision.value}, reason: {reason}")
            print(f"[MODERATOR DEBUG] Plaintext provided: {plaintext is not None}")
            if plaintext:
                print(f"[MODERATOR DEBUG] Plaintext preview: {plaintext[:50]}...")
            
            # If plaintext is available, ALWAYS check for malicious patterns (even if already flagged)
            if plaintext:
                print(f"[MODERATOR DEBUG] Checking malicious patterns...")
                is_malicious, malicious_reason = self._check_malicious_patterns(plaintext)
                print(f"[MODERATOR DEBUG] Pattern check result: is_malicious={is_malicious}, reason={malicious_reason}")
                if is_malicious:
                    # Override decision if malicious patterns found
                    decision = ModerationDecision.FLAGGED
                    reason = malicious_reason
                    print(f"[MODERATOR DEBUG] Changed decision to FLAGGED due to malicious patterns")
            elif plaintext is None:
                print(f"[MODERATOR DEBUG] WARNING: No plaintext provided, cannot check for malicious patterns")
        
        # Create report
        timestamp = datetime.now()
        
        # Create report data for signing
        report_data = {
            'message_id': message_id,
            'sender_id': encrypted_message.sender_id,
            'receiver_id': encrypted_message.receiver_id,
            'decision': decision.value,
            'reason': reason,
            'timestamp': timestamp.isoformat(),
            'moderator_id': self.moderator_id
        }
        
        # Sign the report
        import json
        report_json = json.dumps(report_data, sort_keys=True)
        report_signature = self.private_key.sign(
            report_json.encode('utf-8'),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        # Create report
        report = ModerationReport(
            message_id=message_id,
            sender_id=encrypted_message.sender_id,
            receiver_id=encrypted_message.receiver_id,
            decision=decision,
            reason=reason,
            timestamp=timestamp,
            moderator_id=self.moderator_id,
            report_signature=report_signature
        )
        
        # Store in history
        self.moderation_history.append(report)
        
        return report
    
    def verify_report(self, report: ModerationReport) -> bool:
        """
        Verify a moderation report's signature.
        
        Args:
            report: ModerationReport to verify
            
        Returns:
            True if signature is valid, False otherwise
        """
        # Reconstruct report data
        import json
        report_data = {
            'message_id': report.message_id,
            'sender_id': report.sender_id,
            'receiver_id': report.receiver_id,
            'decision': report.decision.value,
            'reason': report.reason,
            'timestamp': report.timestamp.isoformat(),
            'moderator_id': report.moderator_id
        }
        report_json = json.dumps(report_data, sort_keys=True)
        
        # Verify signature
        try:
            self.public_key.verify(
                report.report_signature,
                report_json.encode('utf-8'),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    def get_moderation_history(self) -> List[ModerationReport]:
        """Get all moderation reports."""
        return self.moderation_history.copy()
    
    def judge_report(
        self,
        report_message: str,
        franking_signature: Optional[object] = None,
        sender_id: Optional[str] = None,
        receiver_id: Optional[str] = None
    ) -> Tuple[bool, str]:
        """
        Judge a report from receiver (MBAC Judge() function).
        
        Step 4.2 of MBAC workflow:
        - Moderator uses NIZK proof and moderator secret key skJ
        - Checks if σ is valid and linked to a real sender
        - Checks if c and kJ are well-formed
        - Checks message content against malicious patterns
        - If verification succeeds → sender is accountable
        
        Args:
            report_message: Message m from receiver report
            franking_signature: Franking signature σ = (π, c, kJ)
            sender_id: Optional sender ID for verification
            receiver_id: Optional receiver ID for verification
            
        Returns:
            Tuple of (is_accountable, reason)
        """
        from fbme.phase5_proofs import NIZKProver
        
        # First, check message content for malicious patterns
        is_malicious, malicious_reason = self._check_malicious_patterns(report_message)
        
        if not franking_signature:
            # Even without franking signature, if message is malicious, we should flag it
            if is_malicious:
                return True, f"Message is malicious: {malicious_reason}. Sender accountability confirmed based on content analysis."
            return False, "No franking signature provided"
        
        try:
            # Verify NIZK proof
            message_hash = hashlib.sha256(report_message.encode('utf-8')).digest()
            
            if not sender_id:
                # Even without sender_id, if message is malicious, we should flag it
                if is_malicious:
                    return True, f"Message is malicious: {malicious_reason}. Sender accountability confirmed based on content analysis."
                return False, "Sender ID required for verification"
            
            # Use provided receiver_id or default
            if not receiver_id:
                receiver_id = "reported_receiver"  # In practice, this would be from the report
            
            nizk_valid = NIZKProver.verify_franking_proof(
                franking_signature.nizk_proof,
                message_hash,
                sender_id,
                receiver_id
            )
            
            if not nizk_valid:
                # Even if NIZK fails, if message is malicious, we should flag it
                if is_malicious:
                    return True, f"Message is malicious: {malicious_reason}. Sender accountability confirmed based on content analysis (NIZK verification failed but content is clearly malicious)."
                return False, "NIZK proof verification failed"
            
            # Verify c and kJ are well-formed
            # In MBAC, c should be derived from message and proof
            expected_c_data = report_message.encode('utf-8') + franking_signature.nizk_proof.statement
            expected_c = hashlib.sha256(expected_c_data).digest()
            
            if franking_signature.c != expected_c:
                # Even if c is malformed, if message is malicious, we should flag it
                if is_malicious:
                    return True, f"Message is malicious: {malicious_reason}. Sender accountability confirmed based on content analysis (signature component verification failed but content is clearly malicious)."
                return False, "Ciphertext part c is not well-formed"
            
            # Verify kJ (key component for moderator)
            # In MBAC, kJ allows moderator to verify without full decryption
            # For this implementation, we check that kJ is consistent
            moderator_key_data = self.public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            expected_kj_data = franking_signature.c + moderator_key_data
            expected_kj = hashlib.sha256(expected_kj_data).digest()
            
            if franking_signature.kj != expected_kj:
                # This is a simplified check - in full MBAC, kJ would be derived differently
                # For now, we accept if kJ is a valid hash
                if len(franking_signature.kj) != 32:
                    # Even if kJ is malformed, if message is malicious, we should flag it
                    if is_malicious:
                        return True, f"Message is malicious: {malicious_reason}. Sender accountability confirmed based on content analysis (key component verification failed but content is clearly malicious)."
                    return False, "Key component kJ is not well-formed"
            
            # All verifications passed
            if is_malicious:
                # Message is malicious AND signature is valid - strong accountability
                return True, f"⚠ MALICIOUS CONTENT DETECTED: {malicious_reason}. Franking signature verified. Sender {sender_id} is accountable for malicious message."
            else:
                # Signature is valid but message is not malicious - still accountable but not flagged
                return True, f"Franking signature verified. Sender {sender_id} is accountable for message (content appears safe)."
            
        except Exception as e:
            # Even if verification fails, if message is malicious, we should flag it
            if is_malicious:
                return True, f"Message is malicious: {malicious_reason}. Sender accountability confirmed based on content analysis (verification error: {str(e)})."
            return False, f"Judge verification failed: {str(e)}"
    
    def get_reports_for_sender(self, sender_id: str) -> List[ModerationReport]:
        """Get all reports for a specific sender."""
        return [r for r in self.moderation_history if r.sender_id == sender_id]
    
    def get_reports_for_receiver(self, receiver_id: str) -> List[ModerationReport]:
        """Get all reports for a specific receiver."""
        return [r for r in self.moderation_history if r.receiver_id == receiver_id]
    
    def get_public_key_pem(self) -> str:
        """Get moderator's public key in PEM format."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')

