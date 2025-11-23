"""
Unit tests for Phase 4: Moderator/Judge
"""

import pytest
from fbme.phase4_moderator import Moderator, ModerationReport, ModerationDecision
from fbme.phase2_sender import Sender, EncryptedMessage
from fbme.phase1_ca import CertificateAuthority
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend


@pytest.fixture
def ca():
    """Create a CA for testing."""
    return CertificateAuthority()


@pytest.fixture
def moderator_key():
    """Create moderator private key for testing."""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    return private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )


@pytest.fixture
def moderator(moderator_key):
    """Create a moderator for testing."""
    return Moderator('judge', moderator_key)


@pytest.fixture
def encrypted_message():
    """Create a mock encrypted message for testing."""
    # Create a minimal encrypted message structure
    return EncryptedMessage(
        ciphertext=b'encrypted_data',
        receiver_id='r1',
        sender_id='s1',
        encrypted_key=b'encrypted_key',
        iv=b'initialization_vector',
        signature=b'signature',
        nonce=b'nonce123456789012345678901234'
    )


class TestModerator:
    """Test cases for Moderator class."""
    
    def test_moderator_initialization(self, moderator):
        """Test moderator can be initialized."""
        assert moderator.moderator_id == 'judge'
        assert moderator.private_key is not None
        assert moderator.public_key is not None
        assert len(moderator.moderation_history) == 0
    
    def test_moderate_message_auto_decision(self, moderator, encrypted_message):
        """Test moderating a message with automatic decision."""
        report = moderator.moderate_message(encrypted_message)
        
        assert report is not None
        assert report.sender_id == 's1'
        assert report.receiver_id == 'r1'
        assert report.moderator_id == 'judge'
        assert report.decision in [ModerationDecision.APPROVED, ModerationDecision.FLAGGED, ModerationDecision.REJECTED]
        assert report.reason is not None
        assert report.report_signature is not None
        assert len(report.message_id) > 0
    
    def test_moderate_message_custom_decision(self, moderator, encrypted_message):
        """Test moderating with custom decision."""
        report = moderator.moderate_message(
            encrypted_message,
            custom_decision=ModerationDecision.REJECTED,
            custom_reason="Test rejection"
        )
        
        assert report.decision == ModerationDecision.REJECTED
        assert report.reason == "Test rejection"
    
    def test_moderation_history(self, moderator, encrypted_message):
        """Test moderation history is maintained."""
        assert len(moderator.moderation_history) == 0
        
        report1 = moderator.moderate_message(encrypted_message)
        assert len(moderator.moderation_history) == 1
        
        # Create another message
        encrypted_message2 = EncryptedMessage(
            ciphertext=b'encrypted_data2',
            receiver_id='r2',
            sender_id='s2',
            encrypted_key=b'encrypted_key2',
            iv=b'initialization_vector2',
            signature=b'signature2',
            nonce=b'nonce223456789012345678901234'
        )
        report2 = moderator.moderate_message(encrypted_message2)
        
        assert len(moderator.moderation_history) == 2
    
    def test_verify_report_valid(self, moderator, encrypted_message):
        """Test verifying a valid report."""
        report = moderator.moderate_message(encrypted_message)
        
        assert moderator.verify_report(report) is True
    
    def test_verify_report_invalid(self, moderator, encrypted_message):
        """Test verifying a tampered report."""
        report = moderator.moderate_message(encrypted_message)
        
        # Tamper with signature
        report.report_signature = b'fake_signature'
        
        assert moderator.verify_report(report) is False
    
    def test_get_reports_for_sender(self, moderator):
        """Test retrieving reports for a specific sender."""
        # Create messages from different senders
        for sender_id in ['s1', 's1', 's2']:
            encrypted_msg = EncryptedMessage(
                ciphertext=b'data',
                receiver_id='r1',
                sender_id=sender_id,
                encrypted_key=b'key',
                iv=b'iv',
                signature=b'sig',
                nonce=b'nonce123456789012345678901234'
            )
            moderator.moderate_message(encrypted_msg)
        
        s1_reports = moderator.get_reports_for_sender('s1')
        assert len(s1_reports) == 2
        assert all(r.sender_id == 's1' for r in s1_reports)
    
    def test_get_reports_for_receiver(self, moderator):
        """Test retrieving reports for a specific receiver."""
        # Create messages to different receivers
        for receiver_id in ['r1', 'r1', 'r2']:
            encrypted_msg = EncryptedMessage(
                ciphertext=b'data',
                receiver_id=receiver_id,
                sender_id='s1',
                encrypted_key=b'key',
                iv=b'iv',
                signature=b'sig',
                nonce=b'nonce123456789012345678901234'
            )
            moderator.moderate_message(encrypted_msg)
        
        r1_reports = moderator.get_reports_for_receiver('r1')
        assert len(r1_reports) == 2
        assert all(r.receiver_id == 'r1' for r in r1_reports)
    
    def test_get_public_key_pem(self, moderator):
        """Test retrieving moderator's public key."""
        public_key_pem = moderator.get_public_key_pem()
        
        assert public_key_pem is not None
        assert 'BEGIN PUBLIC KEY' in public_key_pem
    
    def test_message_id_generation(self, moderator, encrypted_message):
        """Test message ID generation is consistent."""
        message_id1 = moderator._generate_message_id(encrypted_message)
        message_id2 = moderator._generate_message_id(encrypted_message)
        
        assert message_id1 == message_id2
        assert len(message_id1) == 64  # SHA256 hex length


class TestModerationReport:
    """Test cases for ModerationReport dataclass."""
    
    def test_moderation_report_serialization(self, moderator, encrypted_message):
        """Test report can be serialized and deserialized."""
        report = moderator.moderate_message(encrypted_message)
        
        # Serialize
        report_dict = report.to_dict()
        assert isinstance(report_dict, dict)
        assert report_dict['sender_id'] == 's1'
        assert report_dict['decision'] in ['approved', 'rejected', 'flagged', 'pending']
        
        # Deserialize
        report_restored = ModerationReport.from_dict(report_dict)
        assert report_restored.sender_id == report.sender_id
        assert report_restored.decision == report.decision
        assert report_restored.reason == report.reason

