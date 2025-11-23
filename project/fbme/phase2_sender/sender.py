"""
Sender Module with RR-KDPKE Encryption

This module implements:
- Receiver-Revealing Key-Dependent Public Key Encryption (RR-KDPKE)
- Message encryption for specific receivers
- One-time signature generation (basic implementation)
"""

from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os
import json
from dataclasses import dataclass
from typing import List, Optional
import hashlib


@dataclass
class EncryptedMessage:
    """Represents an encrypted message with metadata."""
    ciphertext: bytes
    receiver_id: str
    sender_id: str
    encrypted_key: bytes  # RSA-encrypted AES key
    iv: bytes  # Initialization vector for AES
    signature: bytes  # One-time signature
    nonce: bytes  # Nonce for RR-KDPKE
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            'ciphertext': self.ciphertext.hex(),
            'receiver_id': self.receiver_id,
            'sender_id': self.sender_id,
            'encrypted_key': self.encrypted_key.hex(),
            'iv': self.iv.hex(),
            'signature': self.signature.hex(),
            'nonce': self.nonce.hex()
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'EncryptedMessage':
        """Create from dictionary."""
        return cls(
            ciphertext=bytes.fromhex(data['ciphertext']),
            receiver_id=data['receiver_id'],
            sender_id=data['sender_id'],
            encrypted_key=bytes.fromhex(data['encrypted_key']),
            iv=bytes.fromhex(data['iv']),
            signature=bytes.fromhex(data['signature']),
            nonce=bytes.fromhex(data['nonce'])
        )


class Sender:
    """
    Sender that encrypts messages using RR-KDPKE.
    
    RR-KDPKE (Receiver-Revealing Key-Dependent Public Key Encryption):
    - Encrypts messages for specific receivers
    - Uses hybrid encryption (RSA + AES)
    - Includes receiver ID in encryption process
    """
    
    def __init__(self, sender_id: str, private_key_pem: bytes, receiver_public_keys: dict):
        """
        Initialize a Sender.
        
        Args:
            sender_id: Unique sender identifier
            private_key_pem: Sender's private key in PEM format
            receiver_public_keys: Dict mapping receiver_id -> public_key_pem
        """
        self.sender_id = sender_id
        self.private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
        
        # Store receiver public keys
        self.receiver_public_keys = {}
        for receiver_id, public_key_pem in receiver_public_keys.items():
            self.receiver_public_keys[receiver_id] = serialization.load_pem_public_key(
                public_key_pem.encode('utf-8') if isinstance(public_key_pem, str) else public_key_pem,
                backend=default_backend()
            )
        
        # One-time signature keys (in practice, these would be managed differently)
        self.signature_keys = {}
    
    def _derive_receiver_key(self, receiver_id: str, nonce: bytes) -> bytes:
        """
        Derive a receiver-specific key for RR-KDPKE.
        
        This is a simplified version. In full RR-KDPKE, this would involve
        more complex key derivation based on receiver's public key.
        
        Args:
            receiver_id: Target receiver identifier
            nonce: Random nonce
            
        Returns:
            Derived key bytes
        """
        # Combine receiver ID with nonce for key derivation
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=receiver_id.encode('utf-8'),
            iterations=100000,
            backend=default_backend()
        )
        return kdf.derive(nonce)
    
    def _generate_one_time_signature(self, message: bytes) -> bytes:
        """
        Generate a one-time signature for the message.
        
        In a full implementation, this would use a proper one-time signature scheme.
        For this prototype, we use a simplified approach.
        
        Args:
            message: Message to sign
            
        Returns:
            Signature bytes
        """
        # Simplified one-time signature using sender's private key
        # In practice, this would use a proper OTS scheme
        signature = self.private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return signature
    
    def encrypt_message(
        self,
        message: str,
        receiver_id: str,
        include_signature: bool = True
    ) -> EncryptedMessage:
        """
        Encrypt a message for a specific receiver using RR-KDPKE.
        
        Args:
            message: Plaintext message to encrypt
            receiver_id: Target receiver identifier
            include_signature: Whether to include one-time signature
            
        Returns:
            EncryptedMessage object
            
        Raises:
            ValueError: If receiver_id is not known
        """
        if receiver_id not in self.receiver_public_keys:
            raise ValueError(f"Unknown receiver: {receiver_id}")
        
        receiver_public_key = self.receiver_public_keys[receiver_id]
        
        # Generate random nonce for RR-KDPKE
        nonce = os.urandom(32)
        
        # Generate AES key
        aes_key = os.urandom(32)
        
        # Encrypt AES key with receiver's public key (RSA-OAEP)
        encrypted_key = receiver_public_key.encrypt(
            aes_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        # Encrypt message with AES-GCM
        iv = os.urandom(12)  # 12 bytes for GCM
        cipher = Cipher(
            algorithms.AES(aes_key),
            modes.GCM(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        
        # Add receiver_id to associated data for authentication
        encryptor.authenticate_additional_data(receiver_id.encode('utf-8'))
        
        ciphertext = encryptor.update(message.encode('utf-8')) + encryptor.finalize()
        
        # Combine ciphertext with tag
        full_ciphertext = ciphertext + encryptor.tag
        
        # Generate one-time signature
        signature = b''
        if include_signature:
            # Sign the encrypted message metadata
            message_to_sign = (
                full_ciphertext +
                receiver_id.encode('utf-8') +
                self.sender_id.encode('utf-8') +
                nonce
            )
            signature = self._generate_one_time_signature(message_to_sign)
        
        return EncryptedMessage(
            ciphertext=full_ciphertext,
            receiver_id=receiver_id,
            sender_id=self.sender_id,
            encrypted_key=encrypted_key,
            iv=iv,
            signature=signature,
            nonce=nonce
        )
    
    def get_public_key_pem(self) -> str:
        """Get sender's public key in PEM format."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')

