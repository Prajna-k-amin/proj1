"""
Unit tests for Phase 3: Receiver with Decryption
"""

import pytest
from fbme.phase3_receiver import Receiver, DecryptedMessage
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
def key_pairs(ca):
    """Create key pairs for sender and receiver."""
    # Generate sender key pair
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
    
    # Generate receiver key pair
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
    
    return {
        'sender_private': sender_private_key_pem,
        'sender_public': sender_public_key_pem,
        'receiver_private': receiver_private_key_pem,
        'receiver_public': receiver_public_key_pem
    }


@pytest.fixture
def sender(key_pairs):
    """Create a sender for testing."""
    return Sender(
        's1',
        key_pairs['sender_private'],
        {'r1': key_pairs['receiver_public']}
    )


@pytest.fixture
def receiver(key_pairs):
    """Create a receiver for testing."""
    return Receiver(
        'r1',
        key_pairs['receiver_private'],
        {'s1': key_pairs['sender_public']}
    )


class TestReceiver:
    """Test cases for Receiver class."""
    
    def test_receiver_initialization(self, receiver):
        """Test receiver can be initialized."""
        assert receiver.receiver_id == 'r1'
        assert receiver.private_key is not None
        assert receiver.public_key is not None
        assert len(receiver.sender_public_keys) == 1
    
    def test_decrypt_message_success(self, sender, receiver):
        """Test successful message decryption."""
        original_message = "Hello, this is a secret message!"
        encrypted = sender.encrypt_message(original_message, 'r1', include_signature=True)
        
        decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
        
        assert decrypted.decryption_successful is True
        assert decrypted.plaintext == original_message
        assert decrypted.sender_id == 's1'
        assert decrypted.receiver_id == 'r1'
        assert decrypted.signature_valid is True
    
    def test_decrypt_message_wrong_receiver(self, sender, receiver):
        """Test decryption fails for message intended for different receiver."""
        # Create another receiver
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
        
        # Update sender to know receiver2
        sender.receiver_public_keys['r2'] = serialization.load_pem_public_key(
            receiver2_public_key_pem.encode('utf-8'),
            backend=default_backend()
        )
        
        # Encrypt for receiver2
        encrypted = sender.encrypt_message("Test message", 'r2')
        
        # Try to decrypt with receiver1 (should fail)
        with pytest.raises(ValueError, match="Message is for receiver"):
            receiver.decrypt_message(encrypted)
    
    def test_decrypt_message_without_signature_verification(self, sender, receiver):
        """Test decryption without signature verification."""
        original_message = "Message without signature check"
        encrypted = sender.encrypt_message(original_message, 'r1', include_signature=False)
        
        decrypted = receiver.decrypt_message(encrypted, verify_signature=False)
        
        assert decrypted.decryption_successful is True
        assert decrypted.plaintext == original_message
        # Signature validation should be False when no signature is present
        assert decrypted.signature_valid is False
    
    def test_verify_signature_valid(self, sender, receiver):
        """Test signature verification for valid signature."""
        encrypted = sender.encrypt_message("Signed message", 'r1', include_signature=True)
        
        decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
        
        assert decrypted.signature_valid is True
    
    def test_verify_signature_invalid(self, sender, receiver):
        """Test signature verification fails for tampered signature."""
        encrypted = sender.encrypt_message("Signed message", 'r1', include_signature=True)
        
        # Tamper with signature
        encrypted.signature = b'fake_signature'
        
        decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
        
        # Decryption should succeed but signature should be invalid
        assert decrypted.decryption_successful is True
        assert decrypted.signature_valid is False
    
    def test_verify_signature_unknown_sender(self, sender, receiver):
        """Test signature verification fails for unknown sender."""
        encrypted = sender.encrypt_message("Message", 'r1', include_signature=True)
        encrypted.sender_id = 'unknown_sender'
        
        decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
        
        assert decrypted.signature_valid is False
    
    def test_get_public_key_pem(self, receiver):
        """Test retrieving receiver's public key."""
        public_key_pem = receiver.get_public_key_pem()
        
        assert public_key_pem is not None
        assert 'BEGIN PUBLIC KEY' in public_key_pem


class TestDecryptedMessage:
    """Test cases for DecryptedMessage dataclass."""
    
    def test_decrypted_message_creation(self):
        """Test decrypted message can be created."""
        decrypted = DecryptedMessage(
            plaintext="Test message",
            sender_id='s1',
            receiver_id='r1',
            signature_valid=True,
            decryption_successful=True
        )
        
        assert decrypted.plaintext == "Test message"
        assert decrypted.sender_id == 's1'
        assert decrypted.receiver_id == 'r1'
        assert decrypted.signature_valid is True
        assert decrypted.decryption_successful is True
    
    def test_decrypted_message_serialization(self, sender, receiver):
        """Test decrypted message can be serialized."""
        encrypted = sender.encrypt_message("Test", 'r1')
        decrypted = receiver.decrypt_message(encrypted)
        
        decrypted_dict = decrypted.to_dict()
        assert isinstance(decrypted_dict, dict)
        assert decrypted_dict['plaintext'] == "Test"
        assert decrypted_dict['sender_id'] == 's1'

