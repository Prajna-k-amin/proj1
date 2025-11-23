"""
Unit tests for Phase 1: Certificate Authority
"""

import pytest
from datetime import datetime, timedelta
from fbme.phase1_ca import CertificateAuthority, Certificate


class TestCertificateAuthority:
    """Test cases for CertificateAuthority class."""
    
    def test_ca_initialization(self):
        """Test CA can be initialized."""
        ca = CertificateAuthority()
        assert ca is not None
        assert ca.key_size == 2048
        assert ca.private_key is not None
        assert ca.public_key is not None
    
    def test_ca_public_key_retrieval(self):
        """Test CA public key can be retrieved."""
        ca = CertificateAuthority()
        public_key = ca.get_ca_public_key()
        assert public_key is not None
        assert b'BEGIN PUBLIC KEY' in public_key
    
    def test_issue_sender_certificate(self):
        """Test issuing certificate for a sender."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('s1', 'sender')
        
        assert cert.entity_id == 's1'
        assert cert.entity_type == 'sender'
        assert cert.public_key_pem is not None
        assert 'BEGIN PUBLIC KEY' in cert.public_key_pem
        assert cert.signature is not None
    
    def test_issue_receiver_certificate(self):
        """Test issuing certificate for a receiver."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('r1', 'receiver')
        
        assert cert.entity_id == 'r1'
        assert cert.entity_type == 'receiver'
        assert cert.public_key_pem is not None
    
    def test_issue_moderator_certificate(self):
        """Test issuing certificate for a moderator."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('judge', 'moderator')
        
        assert cert.entity_id == 'judge'
        assert cert.entity_type == 'moderator'
        assert cert.public_key_pem is not None
    
    def test_certificate_storage(self):
        """Test certificates are stored in CA."""
        ca = CertificateAuthority()
        cert1 = ca.issue_certificate('s1', 'sender')
        cert2 = ca.issue_certificate('r1', 'receiver')
        
        assert len(ca.certificates) == 2
        assert ca.get_certificate('s1') == cert1
        assert ca.get_certificate('r1') == cert2
    
    def test_verify_valid_certificate(self):
        """Test verification of valid certificate."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('s1', 'sender')
        
        assert ca.verify_certificate(cert) is True
    
    def test_verify_invalid_signature(self):
        """Test verification fails for tampered certificate."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('s1', 'sender')
        
        # Tamper with signature
        cert.signature = b'fake_signature'
        
        assert ca.verify_certificate(cert) is False
    
    def test_certificate_expiration(self):
        """Test certificate expiration check."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('s1', 'sender', validity_days=0)
        
        # Certificate should expire immediately (or very soon)
        # In practice, we'd wait, but for testing we can check the expiration date
        assert cert.expires_at <= datetime.now() + timedelta(seconds=1)
    
    def test_get_certificate_nonexistent(self):
        """Test retrieving non-existent certificate."""
        ca = CertificateAuthority()
        cert = ca.get_certificate('nonexistent')
        
        assert cert is None
    
    def test_get_public_key_from_certificate(self):
        """Test extracting public key from certificate."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('s1', 'sender')
        public_key_bytes = ca.get_public_key_from_certificate(cert)
        
        assert public_key_bytes is not None
        assert b'BEGIN PUBLIC KEY' in public_key_bytes
    
    def test_certificate_serialization(self):
        """Test certificate can be serialized and deserialized."""
        ca = CertificateAuthority()
        cert = ca.issue_certificate('s1', 'sender')
        
        # Serialize
        cert_dict = cert.to_dict()
        assert isinstance(cert_dict, dict)
        assert cert_dict['entity_id'] == 's1'
        
        # Deserialize
        cert_restored = Certificate.from_dict(cert_dict)
        assert cert_restored.entity_id == cert.entity_id
        assert cert_restored.entity_type == cert.entity_type
        assert cert_restored.public_key_pem == cert.public_key_pem


class TestCertificate:
    """Test cases for Certificate dataclass."""
    
    def test_certificate_creation(self):
        """Test certificate can be created."""
        now = datetime.now()
        cert = Certificate(
            entity_id='s1',
            entity_type='sender',
            public_key_pem='test_key',
            issued_at=now,
            expires_at=now + timedelta(days=365),
            signature=b'test_signature'
        )
        
        assert cert.entity_id == 's1'
        assert cert.entity_type == 'sender'
        assert cert.public_key_pem == 'test_key'
        assert cert.signature == b'test_signature'

