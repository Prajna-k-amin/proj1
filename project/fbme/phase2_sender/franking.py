"""
Franking Signature Module for MBAC

This module implements:
- Franking signature σ = (π, c, kJ) structure
- Message franking for accountability
- Integration with NIZK proofs
"""

from dataclasses import dataclass
from typing import Optional
from fbme.phase5_proofs import NIZKProof
import hashlib
import os


@dataclass
class FrankingSignature:
    """
    Franking signature σ = (π, c, kJ)
    
    Where:
    - π: NIZK proof
    - c: Ciphertext part for moderator
    - kJ: Key component for moderator
    """
    nizk_proof: NIZKProof
    c: bytes  # Ciphertext part for moderator
    kj: bytes  # Key component for moderator (kJ in MBAC notation)
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'nizk_proof': self.nizk_proof.to_dict(),
            'c': self.c.hex(),
            'kj': self.kj.hex()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FrankingSignature':
        """Create from dictionary."""
        return cls(
            nizk_proof=NIZKProof.from_dict(data['nizk_proof']),
            c=bytes.fromhex(data['c']),
            kj=bytes.fromhex(data['kj'])
        )


class FrankingManager:
    """Manages franking signature creation and verification."""
    
    @staticmethod
    def create_franking_signature(
        nizk_proof: NIZKProof,
        message: bytes,
        moderator_public_key: Optional[bytes] = None
    ) -> FrankingSignature:
        """
        Create a franking signature σ = (π, c, kJ).
        
        Args:
            nizk_proof: NIZK proof π
            message: Original message (for creating c)
            moderator_public_key: Optional moderator public key (for creating kJ)
            
        Returns:
            FrankingSignature object
        """
        # Create c: ciphertext part for moderator
        # In MBAC, c is derived from the message and proof
        c_data = message + nizk_proof.statement
        c = hashlib.sha256(c_data).digest()
        
        # Create kJ: key component for moderator
        # In MBAC, kJ allows moderator to verify without full decryption
        if moderator_public_key:
            kj_data = c + moderator_public_key
        else:
            # If no moderator key, use a placeholder
            kj_data = c + b'moderator_key'
        kj = hashlib.sha256(kj_data).digest()
        
        return FrankingSignature(
            nizk_proof=nizk_proof,
            c=c,
            kj=kj
        )
    
    @staticmethod
    def construct_franked_message(message: str, franking_sig: FrankingSignature) -> bytes:
        """
        Construct m_frank = m || σ.
        
        Args:
            message: Original message m
            franking_sig: Franking signature σ
            
        Returns:
            Franked message as bytes
        """
        # Serialize franking signature
        sig_dict = franking_sig.to_dict()
        import json
        sig_json = json.dumps(sig_dict, sort_keys=True)
        
        # Construct m_frank = m || σ
        m_frank = message.encode('utf-8') + b'||' + sig_json.encode('utf-8')
        
        return m_frank
    
    @staticmethod
    def extract_franking_signature(franked_message: bytes) -> tuple[str, FrankingSignature]:
        """
        Extract message and franking signature from m_frank.
        
        Args:
            franked_message: Franked message m_frank = m || σ
            
        Returns:
            Tuple of (message, franking_signature)
        """
        # Split on separator
        parts = franked_message.split(b'||', 1)
        if len(parts) != 2:
            raise ValueError("Invalid franked message format")
        
        message = parts[0].decode('utf-8')
        
        # Deserialize franking signature
        import json
        sig_dict = json.loads(parts[1].decode('utf-8'))
        franking_sig = FrankingSignature.from_dict(sig_dict)
        
        return message, franking_sig

