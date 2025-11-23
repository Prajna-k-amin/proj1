"""
Unit tests for Phase 6: Full System Integration
"""

import pytest
from fbme.phase6_integration import CloudServer, FBMEWorkflow
from fbme.phase2_sender import EncryptedMessage
from fbme.phase4_moderator import ModerationReport, ModerationDecision


class TestCloudServer:
    """Test cases for CloudServer."""
    
    def test_cloud_server_initialization(self):
        """Test cloud server can be initialized."""
        server = CloudServer()
        assert server is not None
        assert len(server.messages) == 0
        assert len(server.message_queue) == 0
    
    def test_receive_message(self):
        """Test receiving a message."""
        server = CloudServer()
        encrypted = EncryptedMessage(
            ciphertext=b'data',
            receiver_id='r1',
            sender_id='s1',
            encrypted_key=b'key',
            iv=b'iv',
            signature=b'sig',
            nonce=b'nonce123456789012345678901234'
        )
        
        message_id = server.receive_message(encrypted)
        
        assert message_id is not None
        assert message_id in server.messages
        assert message_id in server.message_queue
    
    def test_get_pending_messages(self):
        """Test getting pending messages."""
        server = CloudServer()
        encrypted = EncryptedMessage(
            ciphertext=b'data',
            receiver_id='r1',
            sender_id='s1',
            encrypted_key=b'key',
            iv=b'iv',
            signature=b'sig',
            nonce=b'nonce123456789012345678901234'
        )
        
        server.receive_message(encrypted)
        pending = server.get_pending_messages()
        
        assert len(pending) == 1
        assert pending[0] == encrypted
    
    def test_store_moderation_report(self):
        """Test storing moderation report."""
        server = CloudServer()
        encrypted = EncryptedMessage(
            ciphertext=b'data',
            receiver_id='r1',
            sender_id='s1',
            encrypted_key=b'key',
            iv=b'iv',
            signature=b'sig',
            nonce=b'nonce123456789012345678901234'
        )
        
        message_id = server.receive_message(encrypted)
        
        from datetime import datetime
        report = ModerationReport(
            message_id=message_id,
            sender_id='s1',
            receiver_id='r1',
            decision=ModerationDecision.APPROVED,
            reason="Test",
            timestamp=datetime.now(),
            moderator_id='judge',
            report_signature=b'signature'
        )
        
        success = server.store_moderation_report(message_id, report)
        assert success is True
        assert server.messages[message_id].moderation_report == report
        assert message_id not in server.message_queue
    
    def test_get_message_for_receiver(self):
        """Test getting messages for receiver."""
        server = CloudServer()
        encrypted = EncryptedMessage(
            ciphertext=b'data',
            receiver_id='r1',
            sender_id='s1',
            encrypted_key=b'key',
            iv=b'iv',
            signature=b'sig',
            nonce=b'nonce123456789012345678901234'
        )
        
        message_id = server.receive_message(encrypted)
        
        from datetime import datetime
        report = ModerationReport(
            message_id=message_id,
            sender_id='s1',
            receiver_id='r1',
            decision=ModerationDecision.APPROVED,
            reason="Test",
            timestamp=datetime.now(),
            moderator_id='judge',
            report_signature=b'signature'
        )
        server.store_moderation_report(message_id, report)
        
        messages = server.get_message_for_receiver('r1')
        assert len(messages) == 1
        assert messages[0] == encrypted
    
    def test_mark_delivered(self):
        """Test marking message as delivered."""
        server = CloudServer()
        encrypted = EncryptedMessage(
            ciphertext=b'data',
            receiver_id='r1',
            sender_id='s1',
            encrypted_key=b'key',
            iv=b'iv',
            signature=b'sig',
            nonce=b'nonce123456789012345678901234'
        )
        
        message_id = server.receive_message(encrypted)
        success = server.mark_delivered(message_id)
        
        assert success is True
        assert server.messages[message_id].delivered is True


class TestFBMEWorkflow:
    """Test cases for FBMEWorkflow."""
    
    def test_workflow_initialization(self):
        """Test workflow can be initialized."""
        workflow = FBMEWorkflow()
        assert workflow.ca is not None
        assert workflow.cloud_server is not None
        assert len(workflow.senders) == 0
        assert len(workflow.receivers) == 0
    
    def test_register_sender(self):
        """Test registering a sender."""
        workflow = FBMEWorkflow()
        sender = workflow.register_sender('s1')
        
        assert sender is not None
        assert sender.sender_id == 's1'
        assert 's1' in workflow.senders
    
    def test_register_receiver(self):
        """Test registering a receiver."""
        workflow = FBMEWorkflow()
        receiver = workflow.register_receiver('r1')
        
        assert receiver is not None
        assert receiver.receiver_id == 'r1'
        assert 'r1' in workflow.receivers
    
    def test_register_moderator(self):
        """Test registering a moderator."""
        workflow = FBMEWorkflow()
        moderator = workflow.register_moderator()
        
        assert moderator is not None
        assert moderator.moderator_id == 'judge'
        assert workflow.moderator is not None
    
    def test_send_message(self):
        """Test sending a message."""
        workflow = FBMEWorkflow()
        workflow.register_sender('s1')
        workflow.register_receiver('r1')
        
        message_id = workflow.send_message('s1', 'r1', "Test message")
        
        assert message_id is not None
        assert message_id in workflow.cloud_server.messages
    
    def test_moderate_pending_messages(self):
        """Test moderating pending messages."""
        workflow = FBMEWorkflow()
        workflow.register_sender('s1')
        workflow.register_receiver('r1')
        workflow.register_moderator()
        
        workflow.send_message('s1', 'r1', "Test message")
        reports = workflow.moderate_pending_messages()
        
        assert len(reports) == 1
        assert reports[0].sender_id == 's1'
    
    def test_receive_messages(self):
        """Test receiving messages."""
        workflow = FBMEWorkflow()
        workflow.register_sender('s1')
        workflow.register_receiver('r1')
        workflow.register_moderator()
        
        # Send and moderate
        workflow.send_message('s1', 'r1', "Test message")
        workflow.moderate_pending_messages()
        
        # Receive
        decrypted = workflow.receive_messages('r1')
        
        assert len(decrypted) == 1
        assert decrypted[0].decryption_successful is True
        assert decrypted[0].plaintext == "Test message"
    
    def test_full_workflow(self):
        """Test complete workflow."""
        workflow = FBMEWorkflow()
        
        # Setup
        workflow.register_sender('s1')
        workflow.register_receiver('r1')
        workflow.register_moderator()
        
        # Send message
        message_id = workflow.send_message('s1', 'r1', "Hello, World!")
        
        # Moderate
        reports = workflow.moderate_pending_messages()
        assert len(reports) == 1
        
        # Receive
        decrypted = workflow.receive_messages('r1')
        assert len(decrypted) == 1
        assert decrypted[0].plaintext == "Hello, World!"
    
    def test_get_system_status(self):
        """Test getting system status."""
        workflow = FBMEWorkflow()
        workflow.register_sender('s1')
        workflow.register_receiver('r1')
        workflow.register_moderator()
        
        status = workflow.get_system_status()
        
        assert 'ca' in status
        assert 'cloud_server' in status
        assert 'entities' in status
        assert status['entities']['senders'] == ['s1']
        assert status['entities']['receivers'] == ['r1']

