"""
Certificate Authority (CA) Module

This module implements a Certificate Authority that:
- Generates public/private key pairs for all parties
- Issues certificates for Senders, Receivers, and Moderators
- Verifies certificate validity
"""

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime, timedelta
import json


@dataclass
class Certificate:
    """Represents a public key certificate issued by the CA."""
    entity_id: str
    entity_type: str  # 'sender', 'receiver', 'moderator'
    public_key_pem: str
    issued_at: datetime
    expires_at: datetime
    signature: bytes
    
    def to_dict(self) -> dict:
        """Convert certificate to dictionary for serialization."""
        return {
            'entity_id': self.entity_id,
            'entity_type': self.entity_type,
            'public_key_pem': self.public_key_pem,
            'issued_at': self.issued_at.isoformat(),
            'expires_at': self.expires_at.isoformat(),
            'signature': self.signature.hex()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Certificate':
        """Create certificate from dictionary."""
        return cls(
            entity_id=data['entity_id'],
            entity_type=data['entity_type'],
            public_key_pem=data['public_key_pem'],
            issued_at=datetime.fromisoformat(data['issued_at']),
            expires_at=datetime.fromisoformat(data['expires_at']),
            signature=bytes.fromhex(data['signature'])
        )


class CertificateAuthority:
    """
    Certificate Authority that issues and manages certificates.
    
    The CA generates RSA key pairs and issues certificates for:
    - Senders (s1, s2, ...)
    - Receivers (r1, r2, ...)
    - Moderators (judge)
    """
    
    def __init__(self, key_size: int = 2048):
        """
        Initialize the Certificate Authority.
        
        Args:
            key_size: RSA key size in bits (default: 2048)
        """
        self.key_size = key_size
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
        self.certificates: Dict[str, Certificate] = {}
    
    def get_ca_public_key(self) -> bytes:
        """
        Get the CA's public key in PEM format.
        
        Returns:
            CA public key as PEM-encoded bytes
        """
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
    
    def issue_certificate(
        self,
        entity_id: str,
        entity_type: str,
        validity_days: int = 365
    ) -> Certificate:
        """
        Issue a certificate for an entity (sender, receiver, or moderator).
        
        Args:
            entity_id: Unique identifier (e.g., 's1', 'r1', 'judge')
            entity_type: Type of entity ('sender', 'receiver', 'moderator')
            validity_days: Certificate validity period in days
            
        Returns:
            Certificate object
        """
        # Generate key pair for the entity
        entity_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=self.key_size,
            backend=default_backend()
        )
        entity_public_key = entity_private_key.public_key()
        
        # Serialize public key
        public_key_pem = entity_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        # Create certificate data
        issued_at = datetime.now()
        expires_at = issued_at + timedelta(days=validity_days)
        
        # Create certificate payload
        cert_data = {
            'entity_id': entity_id,
            'entity_type': entity_type,
            'public_key_pem': public_key_pem,
            'issued_at': issued_at.isoformat(),
            'expires_at': expires_at.isoformat()
        }
        
        # Sign the certificate
        cert_json = json.dumps(cert_data, sort_keys=True)
        signature = self.private_key.sign(
            cert_json.encode('utf-8'),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        # Create certificate object
        certificate = Certificate(
            entity_id=entity_id,
            entity_type=entity_type,
            public_key_pem=public_key_pem,
            issued_at=issued_at,
            expires_at=expires_at,
            signature=signature
        )
        
        # Store certificate
        self.certificates[entity_id] = certificate
        
        return certificate
    
    def verify_certificate(self, certificate: Certificate) -> bool:
        """
        Verify a certificate's signature and validity.
        
        Args:
            certificate: Certificate to verify
            
        Returns:
            True if certificate is valid, False otherwise
        """
        # Check expiration
        if datetime.now() > certificate.expires_at:
            return False
        
        # Reconstruct certificate data
        cert_data = {
            'entity_id': certificate.entity_id,
            'entity_type': certificate.entity_type,
            'public_key_pem': certificate.public_key_pem,
            'issued_at': certificate.issued_at.isoformat(),
            'expires_at': certificate.expires_at.isoformat()
        }
        cert_json = json.dumps(cert_data, sort_keys=True)
        
        # Verify signature
        try:
            self.public_key.verify(
                certificate.signature,
                cert_json.encode('utf-8'),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False
    
    def get_certificate(self, entity_id: str) -> Optional[Certificate]:
        """
        Retrieve a certificate by entity ID.
        
        Args:
            entity_id: Entity identifier
            
        Returns:
            Certificate if found, None otherwise
        """
        return self.certificates.get(entity_id)
    
    def get_public_key_from_certificate(self, certificate: Certificate) -> bytes:
        """
        Extract public key bytes from a certificate.
        
        Args:
            certificate: Certificate object
            
        Returns:
            Public key as PEM-encoded bytes
        """
        return certificate.public_key_pem.encode('utf-8')

