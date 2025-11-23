"""
Cloud Server Module

This module implements the Cloud Server that:
- Receives encrypted messages from senders
- Stores messages temporarily
- Forwards messages to receivers
- Allows moderator to access messages for moderation
"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
from fbme.phase2_sender import EncryptedMessage
from fbme.phase4_moderator import ModerationReport


@dataclass
class StoredMessage:
    """Represents a message stored in the cloud server."""
    encrypted_message: EncryptedMessage
    received_at: datetime
    delivered: bool = False
    delivered_at: Optional[datetime] = None
    moderation_report: Optional[ModerationReport] = None


class CloudServer:
    """
    Cloud Server that manages encrypted messages.
    
    The cloud server:
    - Receives encrypted messages from senders
    - Stores them temporarily
    - Allows moderator to access for moderation
    - Forwards messages to receivers after moderation
    """
    
    def __init__(self):
        """Initialize the Cloud Server."""
        self.messages: Dict[str, StoredMessage] = {}
        self.message_queue: List[str] = []  # Queue of message IDs waiting for moderation
    
    def receive_message(self, encrypted_message: EncryptedMessage) -> str:
        """
        Receive an encrypted message from a sender.
        
        Args:
            encrypted_message: Encrypted message from sender
            
        Returns:
            Message ID (for tracking)
        """
        # Generate message ID
        import hashlib
        message_data = (
            encrypted_message.sender_id.encode('utf-8') +
            encrypted_message.receiver_id.encode('utf-8') +
            encrypted_message.nonce +
            encrypted_message.iv
        )
        message_id = hashlib.sha256(message_data).hexdigest()
        
        # Store message
        stored_message = StoredMessage(
            encrypted_message=encrypted_message,
            received_at=datetime.now()
        )
        
        self.messages[message_id] = stored_message
        self.message_queue.append(message_id)
        
        return message_id
    
    def get_pending_messages(self) -> List[EncryptedMessage]:
        """
        Get all messages pending moderation.
        
        Returns:
            List of encrypted messages
        """
        pending = []
        for message_id in self.message_queue:
            if message_id in self.messages:
                stored = self.messages[message_id]
                if stored.moderation_report is None:
                    pending.append(stored.encrypted_message)
        return pending
    
    def store_moderation_report(self, message_id: str, report: ModerationReport) -> bool:
        """
        Store a moderation report for a message.
        
        Args:
            message_id: Message ID
            report: Moderation report
            
        Returns:
            True if successful, False if message not found
        """
        if message_id not in self.messages:
            return False
        
        self.messages[message_id].moderation_report = report
        
        # Remove from queue if moderated
        if message_id in self.message_queue:
            self.message_queue.remove(message_id)
        
        return True
    
    def get_message_for_receiver(self, receiver_id: str) -> List[EncryptedMessage]:
        """
        Get all approved messages for a receiver.
        
        Args:
            receiver_id: Receiver identifier
            
        Returns:
            List of encrypted messages
        """
        from fbme.phase4_moderator import ModerationDecision
        
        approved_messages = []
        for stored in self.messages.values():
            if (stored.encrypted_message.receiver_id == receiver_id and
                stored.moderation_report is not None and
                stored.moderation_report.decision == ModerationDecision.APPROVED and
                not stored.delivered):
                approved_messages.append(stored.encrypted_message)
        
        return approved_messages
    
    def mark_delivered(self, message_id: str) -> bool:
        """
        Mark a message as delivered to receiver.
        
        Args:
            message_id: Message ID
            
        Returns:
            True if successful, False if message not found
        """
        if message_id not in self.messages:
            return False
        
        self.messages[message_id].delivered = True
        self.messages[message_id].delivered_at = datetime.now()
        return True
    
    def get_message_status(self, message_id: str) -> Optional[Dict]:
        """
        Get status of a message.
        
        Args:
            message_id: Message ID
            
        Returns:
            Dictionary with message status, or None if not found
        """
        if message_id not in self.messages:
            return None
        
        stored = self.messages[message_id]
        status = {
            'message_id': message_id,
            'sender_id': stored.encrypted_message.sender_id,
            'receiver_id': stored.encrypted_message.receiver_id,
            'received_at': stored.received_at.isoformat(),
            'delivered': stored.delivered,
            'has_moderation_report': stored.moderation_report is not None
        }
        
        if stored.moderation_report:
            status['moderation_decision'] = stored.moderation_report.decision.value
            status['moderation_reason'] = stored.moderation_report.reason
        
        if stored.delivered_at:
            status['delivered_at'] = stored.delivered_at.isoformat()
        
        return status
    
    def get_statistics(self) -> Dict:
        """
        Get server statistics.
        
        Returns:
            Dictionary with statistics
        """
        total = len(self.messages)
        pending = len(self.message_queue)
        delivered = sum(1 for m in self.messages.values() if m.delivered)
        moderated = sum(1 for m in self.messages.values() if m.moderation_report is not None)
        
        from fbme.phase4_moderator import ModerationDecision
        approved = sum(1 for m in self.messages.values() 
                      if m.moderation_report and 
                      m.moderation_report.decision == ModerationDecision.APPROVED)
        rejected = sum(1 for m in self.messages.values() 
                      if m.moderation_report and 
                      m.moderation_report.decision == ModerationDecision.REJECTED)
        flagged = sum(1 for m in self.messages.values() 
                     if m.moderation_report and 
                     m.moderation_report.decision == ModerationDecision.FLAGGED)
        
        return {
            'total_messages': total,
            'pending_moderation': pending,
            'moderated': moderated,
            'approved': approved,
            'rejected': rejected,
            'flagged': flagged,
            'delivered': delivered
        }

