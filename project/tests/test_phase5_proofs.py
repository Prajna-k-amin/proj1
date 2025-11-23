"""
Unit tests for Phase 5: Proofs and Signatures
"""

import pytest
from fbme.phase5_proofs import (
    NIZKProof, OneTimeSignature, ForgeAlgorithm,
    NIZKProver, OneTimeSignatureScheme
)


class TestNIZKProof:
    """Test cases for NIZKProof."""
    
    def test_nizk_proof_creation(self):
        """Test NIZK proof can be created."""
        proof = NIZKProof(
            proof_data=b'proof_data',
            statement=b'statement',
            commitment=b'commitment'
        )
        
        assert proof.proof_data == b'proof_data'
        assert proof.statement == b'statement'
        assert proof.commitment == b'commitment'
    
    def test_nizk_proof_serialization(self):
        """Test NIZK proof can be serialized."""
        proof = NIZKProof(
            proof_data=b'proof_data',
            statement=b'statement',
            commitment=b'commitment'
        )
        
        proof_dict = proof.to_dict()
        assert isinstance(proof_dict, dict)
        assert 'proof_data' in proof_dict
        
        proof_restored = NIZKProof.from_dict(proof_dict)
        assert proof_restored.proof_data == proof.proof_data


class TestNIZKProver:
    """Test cases for NIZKProver."""
    
    def test_generate_franking_proof(self):
        """Test generating a franking proof."""
        message_hash = b'message_hash_123456789012345678901234'
        sender_id = 's1'
        receiver_id = 'r1'
        secret = b'secret_key_123456789012345678901234'
        
        proof = NIZKProver.generate_franking_proof(
            message_hash, sender_id, receiver_id, secret
        )
        
        assert proof is not None
        assert len(proof.proof_data) == 32
        assert len(proof.statement) == 32
        assert len(proof.commitment) == 32
    
    def test_verify_franking_proof_valid(self):
        """Test verifying a valid franking proof."""
        message_hash = b'message_hash_123456789012345678901234'
        sender_id = 's1'
        receiver_id = 'r1'
        secret = b'secret_key_123456789012345678901234'
        
        proof = NIZKProver.generate_franking_proof(
            message_hash, sender_id, receiver_id, secret
        )
        
        is_valid = NIZKProver.verify_franking_proof(
            proof, message_hash, sender_id, receiver_id
        )
        
        assert is_valid is True
    
    def test_verify_franking_proof_invalid_message(self):
        """Test verifying proof with wrong message hash."""
        message_hash = b'message_hash_123456789012345678901234'
        sender_id = 's1'
        receiver_id = 'r1'
        secret = b'secret_key_123456789012345678901234'
        
        proof = NIZKProver.generate_franking_proof(
            message_hash, sender_id, receiver_id, secret
        )
        
        wrong_hash = b'wrong_hash_123456789012345678901234'
        is_valid = NIZKProver.verify_franking_proof(
            proof, wrong_hash, sender_id, receiver_id
        )
        
        assert is_valid is False
    
    def test_verify_franking_proof_invalid_sender(self):
        """Test verifying proof with wrong sender."""
        message_hash = b'message_hash_123456789012345678901234'
        sender_id = 's1'
        receiver_id = 'r1'
        secret = b'secret_key_123456789012345678901234'
        
        proof = NIZKProver.generate_franking_proof(
            message_hash, sender_id, receiver_id, secret
        )
        
        is_valid = NIZKProver.verify_franking_proof(
            proof, message_hash, 's2', receiver_id
        )
        
        assert is_valid is False


class TestOneTimeSignature:
    """Test cases for OneTimeSignature."""
    
    def test_one_time_signature_creation(self):
        """Test one-time signature can be created."""
        sig = OneTimeSignature(
            signature=b'signature',
            public_key=b'public_key',
            message_hash=b'message_hash',
            signature_id='sig123'
        )
        
        assert sig.signature == b'signature'
        assert sig.public_key == b'public_key'
        assert sig.signature_id == 'sig123'
    
    def test_one_time_signature_serialization(self):
        """Test one-time signature can be serialized."""
        sig = OneTimeSignature(
            signature=b'signature',
            public_key=b'public_key',
            message_hash=b'message_hash',
            signature_id='sig123'
        )
        
        sig_dict = sig.to_dict()
        assert isinstance(sig_dict, dict)
        assert 'signature' in sig_dict
        
        sig_restored = OneTimeSignature.from_dict(sig_dict)
        assert sig_restored.signature == sig.signature


class TestOneTimeSignatureScheme:
    """Test cases for OneTimeSignatureScheme."""
    
    def test_generate_key_pair(self):
        """Test generating one-time signature key pair."""
        private_key, public_key = OneTimeSignatureScheme.generate_key_pair()
        
        assert private_key is not None
        assert public_key is not None
        assert len(private_key) == 32
        assert len(public_key) == 32
    
    def test_sign_message(self):
        """Test signing a message."""
        private_key, public_key = OneTimeSignatureScheme.generate_key_pair()
        message = b"Test message"
        signature_id = "sig123"
        
        signature = OneTimeSignatureScheme.sign(message, private_key, signature_id)
        
        assert signature is not None
        assert signature.public_key == public_key
        assert signature.signature_id == signature_id
        assert len(signature.signature) == 32
    
    def test_verify_signature_valid(self):
        """Test verifying a valid signature."""
        private_key, public_key = OneTimeSignatureScheme.generate_key_pair()
        message = b"Test message"
        signature_id = "sig123"
        
        signature = OneTimeSignatureScheme.sign(message, private_key, signature_id)
        is_valid = OneTimeSignatureScheme.verify(signature, message)
        
        assert is_valid is True
    
    def test_verify_signature_invalid_message(self):
        """Test verifying signature with wrong message."""
        private_key, public_key = OneTimeSignatureScheme.generate_key_pair()
        message = b"Test message"
        signature_id = "sig123"
        
        signature = OneTimeSignatureScheme.sign(message, private_key, signature_id)
        wrong_message = b"Wrong message"
        is_valid = OneTimeSignatureScheme.verify(signature, wrong_message)
        
        assert is_valid is False


class TestForgeAlgorithm:
    """Test cases for ForgeAlgorithm."""
    
    def test_forge_signature(self):
        """Test forging a signature."""
        message = b"Test message"
        public_key = b'public_key_123456789012345678901234'
        signature_id = "sig123"
        
        forged_sig = ForgeAlgorithm.forge_signature(message, public_key, signature_id)
        
        assert forged_sig is not None
        assert forged_sig.public_key == public_key
        assert forged_sig.signature_id == signature_id
        assert len(forged_sig.signature) == 32
    
    def test_can_forge(self):
        """Test checking if signature can be forged."""
        message = b"Test message"
        public_key = b'public_key_123456789012345678901234'
        signature_id = "sig123"
        
        forged_sig = ForgeAlgorithm.forge_signature(message, public_key, signature_id)
        can_forge = ForgeAlgorithm.can_forge(forged_sig, message)
        
        # In this prototype, all signatures can potentially be forged (deniability)
        assert can_forge is True

