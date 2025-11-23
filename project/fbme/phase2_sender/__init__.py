"""
Phase 2: Sender Module
Encrypts messages using RR-KDPKE (Receiver-Revealing Key-Dependent Public Key Encryption).
"""

from .sender import Sender, EncryptedMessage
from .franking import FrankingSignature, FrankingManager

__all__ = ['Sender', 'EncryptedMessage', 'FrankingSignature', 'FrankingManager']

