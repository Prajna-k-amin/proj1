"""
FBME Workflow Module

This module implements the complete FBME workflow:
1. CA issues certificates
2. Sender encrypts message
3. Cloud Server receives message
4. Moderator moderates message
5. Receiver receives and decrypts message
"""

from typing import List, Dict, Optional
from fbme.phase1_ca import CertificateAuthority
from fbme.phase2_sender import Sender, FrankingManager
from fbme.phase3_receiver import Receiver
from fbme.phase4_moderator import Moderator
from fbme.phase5_proofs import NIZKProver, OneTimeSignatureScheme
from fbme.phase6_integration.cloud_server import CloudServer
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import hashlib
import os


class FBMEWorkflow:
    """
    Complete FBME workflow orchestrator.
    
    Manages the entire process from certificate issuance to message delivery.
    """
    
    def __init__(self):
        """Initialize the FBME workflow."""
        self.ca = CertificateAuthority()
        self.cloud_server = CloudServer()
        
        # Store entities
        self.senders: Dict[str, Sender] = {}
        self.receivers: Dict[str, Receiver] = {}
        self.moderator: Optional[Moderator] = None
        
        # Key storage (in practice, keys would be managed differently)
        self.private_keys: Dict[str, bytes] = {}
        
        # Temporary storage for plaintext messages (for moderation only)
        # In production, this would use secure storage or the moderator would have decryption keys
        self.message_plaintexts: Dict[str, str] = {}
        
        # Storage for franking signatures (for MBAC workflow)
        self.franking_signatures: Dict[str, object] = {}
        
        # Key management: Store multiple key pairs per entity
        self.key_pairs: Dict[str, List[Dict]] = {}  # entity_id -> [{'key_id': str, 'private_key': bytes, 'public_key': str}]
    
    def setup_ca(self) -> CertificateAuthority:
        """Setup and return the Certificate Authority."""
        return self.ca
    
    def register_sender(self, sender_id: str) -> Sender:
        """
        Register a sender with the system.
        
        Args:
            sender_id: Sender identifier
            
        Returns:
            Sender object
        """
        # Issue certificate
        cert = self.ca.issue_certificate(sender_id, 'sender')
        
        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        private_key_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        self.private_keys[f'sender_{sender_id}'] = private_key_pem
        
        # Store key pair info
        public_key_pem = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        key_id = f"{sender_id}_key1"
        if sender_id not in self.key_pairs:
            self.key_pairs[sender_id] = []
        self.key_pairs[sender_id].append({
            'key_id': key_id,
            'private_key': private_key_pem,
            'public_key': public_key_pem,
            'entity_type': 'sender'
        })
        
        # Get receiver public keys
        receiver_public_keys = {}
        for receiver_id, receiver in self.receivers.items():
            receiver_public_keys[receiver_id] = receiver.get_public_key_pem()
        
        # Create sender
        sender = Sender(sender_id, private_key_pem, receiver_public_keys)
        self.senders[sender_id] = sender
        
        return sender
    
    def register_receiver(self, receiver_id: str) -> Receiver:
        """
        Register a receiver with the system.
        
        Args:
            receiver_id: Receiver identifier
            
        Returns:
            Receiver object
        """
        # Issue certificate
        cert = self.ca.issue_certificate(receiver_id, 'receiver')
        
        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        private_key_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        self.private_keys[f'receiver_{receiver_id}'] = private_key_pem
        
        # Store key pair info
        public_key_pem = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        key_id = f"{receiver_id}_key1"
        if receiver_id not in self.key_pairs:
            self.key_pairs[receiver_id] = []
        self.key_pairs[receiver_id].append({
            'key_id': key_id,
            'private_key': private_key_pem,
            'public_key': public_key_pem,
            'entity_type': 'receiver'
        })
        
        # Get sender public keys
        sender_public_keys = {}
        for sender_id, sender in self.senders.items():
            sender_public_keys[sender_id] = sender.get_public_key_pem()
        
        # Create receiver
        receiver = Receiver(receiver_id, private_key_pem, sender_public_keys)
        self.receivers[receiver_id] = receiver
        
        # Update existing senders with new receiver's public key
        receiver_public_key_pem = receiver.get_public_key_pem()
        for sender in self.senders.values():
            receiver_pub_key = serialization.load_pem_public_key(
                receiver_public_key_pem.encode('utf-8'),
                backend=default_backend()
            )
            sender.receiver_public_keys[receiver_id] = receiver_pub_key
        
        return receiver
    
    def register_moderator(self, moderator_id: str = 'judge') -> Moderator:
        """
        Register a moderator with the system.
        
        Args:
            moderator_id: Moderator identifier
            
        Returns:
            Moderator object
        """
        # Issue certificate
        cert = self.ca.issue_certificate(moderator_id, 'moderator')
        
        # Generate private key
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        private_key_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        self.private_keys[f'moderator_{moderator_id}'] = private_key_pem
        
        # Create moderator
        moderator = Moderator(moderator_id, private_key_pem)
        self.moderator = moderator
        
        return moderator
    
    def send_message(
        self,
        sender_id: str,
        receiver_id: str,
        message: str,
        include_proof: bool = True,
        sender_key_id: Optional[str] = None,
        receiver_key_id: Optional[str] = None
    ) -> str:
        """
        Send a message through the system.
        
        Args:
            sender_id: Sender identifier
            receiver_id: Receiver identifier
            message: Message content
            include_proof: Whether to include NIZK proof
            sender_key_id: Optional specific sender key to use
            receiver_key_id: Optional specific receiver key to use
            
        Returns:
            Message ID
        """
        # If specific keys are requested, create temporary sender/receiver with those keys
        if sender_key_id or receiver_key_id:
            # Get the key pair
            if sender_key_id:
                sender_key_info = None
                for key_info in self.key_pairs.get(sender_id, []):
                    if key_info['key_id'] == sender_key_id:
                        sender_key_info = key_info
                        break
                if not sender_key_info:
                    raise ValueError(f"Key {sender_key_id} not found for sender {sender_id}")
                
                # Create temporary sender with selected key
                receiver_public_keys = {}
                if receiver_key_id:
                    # Get receiver's public key from selected key pair
                    for key_info in self.key_pairs.get(receiver_id, []):
                        if key_info['key_id'] == receiver_key_id:
                            receiver_public_keys[receiver_id] = key_info['public_key']
                            break
                else:
                    # Use default receiver public keys
                    for rid, receiver in self.receivers.items():
                        receiver_public_keys[rid] = receiver.get_public_key_pem()
                
                sender = Sender(sender_id, sender_key_info['private_key'].encode('utf-8') if isinstance(sender_key_info['private_key'], str) else sender_key_info['private_key'], receiver_public_keys)
            else:
                if sender_id not in self.senders:
                    raise ValueError(f"Sender {sender_id} not registered")
                sender = self.senders[sender_id]
        else:
            if sender_id not in self.senders:
                raise ValueError(f"Sender {sender_id} not registered")
            sender = self.senders[sender_id]
        
        # Step 2.1: Create franking signature σ = (π, c, kJ) - MBAC workflow
        # Always create franking signature if moderator exists (for MBAC workflow)
        franking_sig = None
        if self.moderator:  # Always include proof if moderator exists
            # Generate NIZK proof π
            message_hash = hashlib.sha256(message.encode('utf-8')).digest()
            secret = os.urandom(32)  # Secret for proof
            proof = NIZKProver.generate_franking_proof(
                message_hash, sender_id, receiver_id, secret
            )
            
            # Get moderator public key for creating kJ
            moderator_public_key = self.moderator.get_public_key_pem().encode('utf-8')
            
            # Create franking signature σ = (π, c, kJ)
            franking_sig = FrankingManager.create_franking_signature(
                proof,
                message.encode('utf-8'),
                moderator_public_key
            )
            
            # Step 2.2: Construct m_frank = m || σ
            m_frank = FrankingManager.construct_franked_message(message, franking_sig)
            
            # Encrypt m_frank instead of just m
            encrypted = sender.encrypt_message(m_frank.decode('utf-8'), receiver_id, include_signature=True)
        else:
            # Fallback: encrypt original message if no proof requested
            encrypted = sender.encrypt_message(message, receiver_id, include_signature=True)
        
        # Send to cloud server
        message_id = self.cloud_server.receive_message(encrypted)
        
        # Store plaintext temporarily for moderation (moderator needs to check content)
        # In production, moderator would have special decryption capabilities
        self.message_plaintexts[message_id] = message
        
        # Debug: Verify message ID matches what we'll use in moderation
        verify_msg_data = (
            encrypted.sender_id.encode('utf-8') +
            encrypted.receiver_id.encode('utf-8') +
            encrypted.nonce +
            encrypted.iv
        )
        verify_msg_id = hashlib.sha256(verify_msg_data).hexdigest()
        if verify_msg_id != message_id:
            print(f"[WORKFLOW WARNING] Message ID mismatch! Cloud server: {message_id[:16]}..., Calculated: {verify_msg_id[:16]}...")
        else:
            print(f"[WORKFLOW DEBUG] Message ID verified: {message_id[:16]}...")
        
        # Store franking signature for later use (e.g., receiver reporting)
        if franking_sig:
            self.franking_signatures[message_id] = franking_sig
        
        return message_id
    
    def moderate_pending_messages(self) -> List:
        """
        Moderate all pending messages.
        
        Returns:
            List of moderation reports
        """
        if self.moderator is None:
            raise ValueError("Moderator not registered")
        
        pending = self.cloud_server.get_pending_messages()
        reports = []
        
        for encrypted in pending:
            # Find message ID
            import hashlib
            message_data = (
                encrypted.sender_id.encode('utf-8') +
                encrypted.receiver_id.encode('utf-8') +
                encrypted.nonce +
                encrypted.iv
            )
            message_id = hashlib.sha256(message_data).hexdigest()
            
            # Get plaintext for moderation (moderator needs to check content)
            plaintext = self.message_plaintexts.get(message_id)
            
            # Debug: Log plaintext status
            print(f"[WORKFLOW DEBUG] Message ID: {message_id[:16]}...")
            print(f"[WORKFLOW DEBUG] Plaintext available: {plaintext is not None}")
            print(f"[WORKFLOW DEBUG] Total plaintexts stored: {len(self.message_plaintexts)}")
            print(f"[WORKFLOW DEBUG] All message IDs: {list(self.message_plaintexts.keys())[:5]}")
            if plaintext:
                print(f"[WORKFLOW DEBUG] Plaintext preview: {plaintext[:50]}...")
                print(f"[WORKFLOW DEBUG] Plaintext length: {len(plaintext)}")
            else:
                print(f"[WORKFLOW DEBUG] WARNING: Plaintext not found for message_id: {message_id[:16]}...")
                print(f"[WORKFLOW DEBUG] Available message IDs: {list(self.message_plaintexts.keys())[:5]}")
                # Try to find by matching encrypted message properties
                for stored_id, stored_plaintext in self.message_plaintexts.items():
                    # Check if this might be the same message
                    stored_msg_data = (
                        encrypted.sender_id.encode('utf-8') +
                        encrypted.receiver_id.encode('utf-8') +
                        encrypted.nonce +
                        encrypted.iv
                    )
                    stored_msg_id = hashlib.sha256(stored_msg_data).hexdigest()
                    if stored_msg_id == message_id:
                        plaintext = stored_plaintext
                        print(f"[WORKFLOW DEBUG] Found plaintext by recalculating message ID!")
                        break
            
            # Moderate message with plaintext if available
            report = self.moderator.moderate_message(encrypted, plaintext=plaintext)
            
            # Debug: Log moderation result
            print(f"[WORKFLOW DEBUG] Moderation decision: {report.decision.value}")
            print(f"[WORKFLOW DEBUG] Moderation reason: {report.reason[:100]}")
            
            # Store report in cloud server
            self.cloud_server.store_moderation_report(message_id, report)
            reports.append(report)
            
            # Clean up plaintext after moderation (privacy)
            if message_id in self.message_plaintexts:
                del self.message_plaintexts[message_id]
        
        return reports
    
    def receive_messages(self, receiver_id: str, receiver_key_id: Optional[str] = None) -> List:
        """
        Receive and decrypt messages for a receiver.
        
        Args:
            receiver_id: Receiver identifier
            receiver_key_id: Optional specific receiver key to use for decryption
            
        Returns:
            List of decrypted messages
        """
        # If specific key is requested, create temporary receiver with that key
        if receiver_key_id:
            receiver_key_info = None
            for key_info in self.key_pairs.get(receiver_id, []):
                if key_info['key_id'] == receiver_key_id:
                    receiver_key_info = key_info
                    break
            if not receiver_key_info:
                raise ValueError(f"Key {receiver_key_id} not found for receiver {receiver_id}")
            
            # Create temporary receiver with selected key
            sender_public_keys = {}
            for sender_id, sender in self.senders.items():
                sender_public_keys[sender_id] = sender.get_public_key_pem()
            
            receiver = Receiver(receiver_id, receiver_key_info['private_key'].encode('utf-8') if isinstance(receiver_key_info['private_key'], str) else receiver_key_info['private_key'], sender_public_keys)
        else:
            if receiver_id not in self.receivers:
                raise ValueError(f"Receiver {receiver_id} not registered")
            
            receiver = self.receivers[receiver_id]
        
        # Get approved messages from cloud server
        encrypted_messages = self.cloud_server.get_message_for_receiver(receiver_id)
        
        decrypted_messages = []
        for encrypted in encrypted_messages:
            # Decrypt message (may contain m_frank = m || σ)
            # IMPORTANT: Verify signature BEFORE extracting franking (signature is on encrypted message, not plaintext)
            decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
            
            # Extract original message and franking signature from m_frank if present
            # Note: Signature verification happens on the encrypted message, so it's valid even after extracting franking
            try:
                from fbme.phase2_sender import FrankingManager
                original_message, franking_sig = FrankingManager.extract_franking_signature(
                    decrypted.plaintext.encode('utf-8')
                )
                # Replace plaintext with original message
                decrypted.plaintext = original_message
                # Store franking signature for potential reporting
                decrypted.franking_signature = franking_sig
            except (ValueError, AttributeError, Exception) as e:
                # Not a franked message, use as-is
                # Signature verification already happened above, so it's still valid
                pass
            
            decrypted_messages.append(decrypted)
            
            # Mark as delivered
            import hashlib
            message_data = (
                encrypted.sender_id.encode('utf-8') +
                encrypted.receiver_id.encode('utf-8') +
                encrypted.nonce +
                encrypted.iv
            )
            message_id = hashlib.sha256(message_data).hexdigest()
            self.cloud_server.mark_delivered(message_id)
        
        return decrypted_messages
    
    def get_system_status(self) -> Dict:
        """
        Get overall system status.
        
        Returns:
            Dictionary with system status
        """
        return {
            'ca': {
                'certificates_issued': len(self.ca.certificates)
            },
            'cloud_server': self.cloud_server.get_statistics(),
            'entities': {
                'senders': list(self.senders.keys()),
                'receivers': list(self.receivers.keys()),
                'moderator': self.moderator.moderator_id if self.moderator else None
            }
        }
    
    def get_available_keys(self, entity_id: str) -> List[Dict]:
        """
        Get available key pairs for an entity.
        
        Args:
            entity_id: Sender or receiver identifier
            
        Returns:
            List of key pair dictionaries
        """
        return self.key_pairs.get(entity_id, [])
    
    def add_key_pair(self, entity_id: str, entity_type: str = 'sender') -> Dict:
        """
        Add a new key pair for an entity.
        
        Args:
            entity_id: Entity identifier
            entity_type: 'sender' or 'receiver'
            
        Returns:
            Key pair dictionary
        """
        # Generate new key pair
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        private_key_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        public_key_pem = private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        # Generate key ID
        key_count = len(self.key_pairs.get(entity_id, [])) + 1
        key_id = f"{entity_id}_key{key_count}"
        
        # Store key pair
        if entity_id not in self.key_pairs:
            self.key_pairs[entity_id] = []
        
        key_info = {
            'key_id': key_id,
            'private_key': private_key_pem.decode('utf-8') if isinstance(private_key_pem, bytes) else private_key_pem,
            'public_key': public_key_pem,
            'entity_type': entity_type
        }
        self.key_pairs[entity_id].append(key_info)
        
        return key_info
    
    def report_malicious_content(
        self,
        receiver_id: str,
        message_id: Optional[str] = None,
        decrypted_message: Optional[object] = None
    ) -> dict:
        """
        Report malicious content (MBAC Report() function).
        
        Step 4.1: Receiver runs Report()
        - Verifies NIZK proof in σ
        - If valid → sends report = (m, σ) to moderator
        
        Args:
            receiver_id: Receiver identifier
            message_id: Optional message ID
            decrypted_message: Optional decrypted message object
            
        Returns:
            Report dictionary
        """
        if receiver_id not in self.receivers:
            raise ValueError(f"Receiver {receiver_id} not registered")
        
        receiver = self.receivers[receiver_id]
        
        # If decrypted message not provided, get it
        if decrypted_message is None:
            messages = self.receive_messages(receiver_id)
            if not messages:
                raise ValueError("No messages available for reporting")
            decrypted_message = messages[0]  # Use first message
        
        # Get franking signature if available
        franking_sig = None
        if hasattr(decrypted_message, 'franking_signature'):
            franking_sig = decrypted_message.franking_signature
        elif message_id and message_id in self.franking_signatures:
            franking_sig = self.franking_signatures[message_id]
        
        # Call receiver's report function
        report = receiver.report_malicious_content(decrypted_message, franking_sig)
        
        return report
    
    def judge_report(
        self,
        report: dict
    ) -> tuple[bool, str]:
        """
        Judge a report from receiver (MBAC Judge() function).
        
        Step 4.2: Moderator runs Judge()
        - Uses NIZK proof and moderator secret key skJ
        - Checks if σ is valid and linked to a real sender
        - Checks if c and kJ are well-formed
        - If verification succeeds → sender is accountable
        
        Args:
            report: Report dictionary from receiver (contains m, σ)
            
        Returns:
            Tuple of (is_accountable, reason)
        """
        if self.moderator is None:
            raise ValueError("Moderator not registered")
        
        # Extract data from report
        message = report.get('message')
        sender_id = report.get('sender_id')
        franking_sig_dict = report.get('franking_signature')
        
        if not message or not sender_id:
            return False, "Invalid report: missing message or sender_id"
        
        # Reconstruct franking signature if available
        franking_sig = None
        if franking_sig_dict:
            from fbme.phase2_sender import FrankingSignature
            franking_sig = FrankingSignature.from_dict(franking_sig_dict)
        
        # Call moderator's judge function
        receiver_id = report.get('receiver_id', None)
        is_accountable, reason = self.moderator.judge_report(
            message,
            franking_sig,
            sender_id,
            receiver_id
        )
        
        return is_accountable, reason

