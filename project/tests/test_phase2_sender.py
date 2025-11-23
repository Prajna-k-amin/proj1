"""
Unit tests for Phase 2: Sender with RR-KDPKE Encryption
"""

import pytest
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
def receiver_keys(ca):
    """Create receiver keys for testing."""
    cert_r1 = ca.issue_certificate('r1', 'receiver')
    cert_r2 = ca.issue_certificate('r2', 'receiver')
    
    return {
        'r1': cert_r1.public_key_pem,
        'r2': cert_r2.public_key_pem
    }


@pytest.fixture
def sender_private_key(ca):
    """Create sender private key for testing."""
    cert_s1 = ca.issue_certificate('s1', 'sender')
    
    # Generate a private key for the sender (in practice, this would come from the cert)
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
def sender(sender_private_key, receiver_keys):
    """Create a sender for testing."""
    return Sender('s1', sender_private_key, receiver_keys)


class TestSender:
    """Test cases for Sender class."""
    
    def test_sender_initialization(self, sender):
        """Test sender can be initialized."""
        assert sender.sender_id == 's1'
        assert sender.private_key is not None
        assert sender.public_key is not None
        assert len(sender.receiver_public_keys) == 2
    
    def test_encrypt_message_success(self, sender):
        """Test successful message encryption."""
        message = "Hello, this is a test message!"
        encrypted = sender.encrypt_message(message, 'r1')
        
        assert encrypted is not None
        assert encrypted.receiver_id == 'r1'
        assert encrypted.sender_id == 's1'
        assert encrypted.ciphertext is not None
        assert encrypted.encrypted_key is not None
        assert encrypted.iv is not None
        assert encrypted.nonce is not None
        assert len(encrypted.ciphertext) > 0
    
    def test_encrypt_message_unknown_receiver(self, sender):
        """Test encryption fails for unknown receiver."""
        message = "Test message"
        
        with pytest.raises(ValueError, match="Unknown receiver"):
            sender.encrypt_message(message, 'unknown_receiver')
    
    def test_encrypt_message_with_signature(self, sender):
        """Test encryption includes signature."""
        message = "Signed message"
        encrypted = sender.encrypt_message(message, 'r1', include_signature=True)
        
        assert encrypted.signature is not None
        assert len(encrypted.signature) > 0
    
    def test_encrypt_message_without_signature(self, sender):
        """Test encryption without signature."""
        message = "Unsigned message"
        encrypted = sender.encrypt_message(message, 'r1', include_signature=False)
        
        assert encrypted.signature == b''
    
    def test_encrypt_different_receivers(self, sender):
        """Test encryption for different receivers produces different ciphertexts."""
        message = "Same message for different receivers"
        
        encrypted_r1 = sender.encrypt_message(message, 'r1')
        encrypted_r2 = sender.encrypt_message(message, 'r2')
        
        assert encrypted_r1.receiver_id == 'r1'
        assert encrypted_r2.receiver_id == 'r2'
        # Ciphertexts should be different (due to random IV and key)
        assert encrypted_r1.ciphertext != encrypted_r2.ciphertext
        assert encrypted_r1.encrypted_key != encrypted_r2.encrypted_key
    
    def test_encrypt_same_message_twice(self, sender):
        """Test encrypting same message twice produces different ciphertexts."""
        message = "Same message encrypted twice"
        
        encrypted1 = sender.encrypt_message(message, 'r1')
        encrypted2 = sender.encrypt_message(message, 'r1')
        
        # Due to random IV and key, ciphertexts should differ
        assert encrypted1.ciphertext != encrypted2.ciphertext
        assert encrypted1.iv != encrypted2.iv
        assert encrypted1.nonce != encrypted2.nonce
    
    def test_get_public_key_pem(self, sender):
        """Test retrieving sender's public key."""
        public_key_pem = sender.get_public_key_pem()
        
        assert public_key_pem is not None
        assert 'BEGIN PUBLIC KEY' in public_key_pem


class TestEncryptedMessage:
    """Test cases for EncryptedMessage dataclass."""
    
    def test_encrypted_message_serialization(self, sender):
        """Test encrypted message can be serialized and deserialized."""
        message = "Test message for serialization"
        encrypted = sender.encrypt_message(message, 'r1')
        
        # Serialize
        encrypted_dict = encrypted.to_dict()
        assert isinstance(encrypted_dict, dict)
        assert encrypted_dict['receiver_id'] == 'r1'
        assert encrypted_dict['sender_id'] == 's1'
        
        # Deserialize
        encrypted_restored = EncryptedMessage.from_dict(encrypted_dict)
        assert encrypted_restored.receiver_id == encrypted.receiver_id
        assert encrypted_restored.sender_id == encrypted.sender_id
        assert encrypted_restored.ciphertext == encrypted.ciphertext
        assert encrypted_restored.encrypted_key == encrypted.encrypted_key

