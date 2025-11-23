"""
Phase 5: Proofs and Signatures Module
NIZK proofs for franking and enhanced one-time signatures.
"""

from .proofs import (
    NIZKProof, 
    OneTimeSignature, 
    ForgeAlgorithm,
    NIZKProver,
    OneTimeSignatureScheme
)

__all__ = [
    'NIZKProof', 
    'OneTimeSignature', 
    'ForgeAlgorithm',
    'NIZKProver',
    'OneTimeSignatureScheme'
]

