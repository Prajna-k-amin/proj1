"""
Receiver Module with Decryption

This module implements:
- Message decryption using receiver's private key
- Sender signature verification
- Message authentication
"""

import hashlib
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from dataclasses import dataclass
from typing import Optional
from fbme.phase2_sender import EncryptedMessage


@dataclass
class DecryptedMessage:
    """Represents a decrypted message with verification status."""
    plaintext: str
    sender_id: str
    receiver_id: str
    signature_valid: bool
    decryption_successful: bool
    franking_signature: Optional[object] = None  # Optional franking signature σ
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            'plaintext': self.plaintext,
            'sender_id': self.sender_id,
            'receiver_id': self.receiver_id,
            'signature_valid': self.signature_valid,
            'decryption_successful': self.decryption_successful
        }


class Receiver:
    """
    Receiver that decrypts messages and verifies sender signatures.
    
    The receiver:
    - Decrypts messages encrypted with their public key
    - Verifies one-time signatures from senders
    - Authenticates message integrity
    """
    
    def __init__(self, receiver_id: str, private_key_pem: bytes, sender_public_keys: dict):
        """
        Initialize a Receiver.
        
        Args:
            receiver_id: Unique receiver identifier
            private_key_pem: Receiver's private key in PEM format
            sender_public_keys: Dict mapping sender_id -> public_key_pem
        """
        self.receiver_id = receiver_id
        self.private_key = serialization.load_pem_private_key(
            private_key_pem,
            password=None,
            backend=default_backend()
        )
        self.public_key = self.private_key.public_key()
        
        # Store sender public keys for signature verification
        self.sender_public_keys = {}
        for sender_id, public_key_pem in sender_public_keys.items():
            self.sender_public_keys[sender_id] = serialization.load_pem_public_key(
                public_key_pem.encode('utf-8') if isinstance(public_key_pem, str) else public_key_pem,
                backend=default_backend()
            )
    
    def decrypt_message(
        self,
        encrypted_message: EncryptedMessage,
        verify_signature: bool = True
    ) -> DecryptedMessage:
        """
        Decrypt an encrypted message.
        
        Args:
            encrypted_message: EncryptedMessage to decrypt
            verify_signature: Whether to verify sender's signature
            
        Returns:
            DecryptedMessage object
            
        Raises:
            ValueError: If message is not for this receiver or decryption fails
        """
        # Verify this message is for this receiver
        if encrypted_message.receiver_id != self.receiver_id:
            raise ValueError(
                f"Message is for receiver '{encrypted_message.receiver_id}', "
                f"but this is receiver '{self.receiver_id}'"
            )
        
        try:
            # Decrypt the AES key using receiver's private key
            aes_key = self.private_key.decrypt(
                encrypted_message.encrypted_key,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            # Extract ciphertext and tag (last 16 bytes are the GCM tag)
            if len(encrypted_message.ciphertext) < 16:
                raise ValueError("Ciphertext too short")
            
            ciphertext = encrypted_message.ciphertext[:-16]
            tag = encrypted_message.ciphertext[-16:]
            
            # Decrypt message with AES-GCM
            cipher = Cipher(
                algorithms.AES(aes_key),
                modes.GCM(encrypted_message.iv, tag),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            
            # Add receiver_id to associated data (must match encryption)
            decryptor.authenticate_additional_data(self.receiver_id.encode('utf-8'))
            
            plaintext_bytes = decryptor.update(ciphertext) + decryptor.finalize()
            plaintext = plaintext_bytes.decode('utf-8')
            
            decryption_successful = True
            
        except Exception as e:
            # Decryption failed
            plaintext = ""
            decryption_successful = False
        
        # Verify signature if requested
        signature_valid = False
        if verify_signature and decryption_successful:
            signature_valid = self._verify_signature(encrypted_message)
        
        return DecryptedMessage(
            plaintext=plaintext,
            sender_id=encrypted_message.sender_id,
            receiver_id=encrypted_message.receiver_id,
            signature_valid=signature_valid,
            decryption_successful=decryption_successful,
            franking_signature=None  # Will be set by workflow if franked message
        )
    
    def _verify_signature(self, encrypted_message: EncryptedMessage) -> bool:
        """
        Verify the one-time signature on an encrypted message.
        
        Args:
            encrypted_message: EncryptedMessage with signature
            
        Returns:
            True if signature is valid, False otherwise
        """
        if not encrypted_message.signature or len(encrypted_message.signature) == 0:
            return False
        
        if encrypted_message.sender_id not in self.sender_public_keys:
            return False
        
        sender_public_key = self.sender_public_keys[encrypted_message.sender_id]
        
        # Reconstruct the message that was signed
        message_to_verify = (
            encrypted_message.ciphertext +
            encrypted_message.receiver_id.encode('utf-8') +
            encrypted_message.sender_id.encode('utf-8') +
            encrypted_message.nonce
        )
        
        try:
            sender_public_key.verify(
                encrypted_message.signature,
                message_to_verify,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            # Debug: Log signature verification failure
            import warnings
            warnings.warn(f"Signature verification failed for sender {encrypted_message.sender_id}: {str(e)}")
            return False
    
    def get_public_key_pem(self) -> str:
        """Get receiver's public key in PEM format."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
    
    def report_malicious_content(
        self,
        decrypted_message: DecryptedMessage,
        franking_signature: Optional[object] = None
    ) -> dict:
        """
        Report malicious content to moderator (MBAC Report() function).
        
        Step 4.1 of MBAC workflow:
        - Verifies NIZK proof in σ
        - If valid → sends report = (m, σ) to moderator
        
        Args:
            decrypted_message: Decrypted message containing m
            franking_signature: Optional franking signature σ (if available)
            
        Returns:
            Dictionary with report data (m, σ)
        """
        from fbme.phase5_proofs import NIZKProver
        
        report = {
            'message': decrypted_message.plaintext,
            'sender_id': decrypted_message.sender_id,
            'receiver_id': decrypted_message.receiver_id,
            'franking_signature': None,
            'nizk_proof_valid': False,
            'has_franking_signature': False
        }
        
        # If franking signature is provided, verify NIZK proof
        if franking_signature:
            report['has_franking_signature'] = True
            try:
                message_hash = hashlib.sha256(decrypted_message.plaintext.encode('utf-8')).digest()
                nizk_valid = NIZKProver.verify_franking_proof(
                    franking_signature.nizk_proof,
                    message_hash,
                    decrypted_message.sender_id,
                    decrypted_message.receiver_id
                )
                report['nizk_proof_valid'] = nizk_valid
                report['franking_signature'] = franking_signature.to_dict() if hasattr(franking_signature, 'to_dict') else None
                if not nizk_valid:
                    report['nizk_error'] = "NIZK proof verification failed - signature may be invalid or message was modified"
            except Exception as e:
                report['nizk_proof_valid'] = False
                report['nizk_error'] = f"NIZK proof verification error: {str(e)}"
        else:
            report['nizk_error'] = "No franking signature available - message was sent without MBAC proof (may be an older message)"
        
        return report

