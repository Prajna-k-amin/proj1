"""
CloudSim Plus Integration with FBME Workflow

This module integrates CloudSim Plus simulation with the FBME workflow
to simulate cloud infrastructure for message processing.
"""

from typing import Dict, List, Optional
from fbme.phase6_integration.cloudsim_simulation import (
    CloudSimulation, Host, VirtualMachine, Cloudlet, TaskType, TaskStatus
)
from fbme.phase6_integration.workflow import FBMEWorkflow
import hashlib
import time


class FBMECloudSimWorkflow(FBMEWorkflow):
    """
    FBME Workflow with CloudSim Plus simulation.
    
    Extends FBMEWorkflow to include cloud infrastructure simulation
    for realistic performance evaluation.
    """
    
    def __init__(self, enable_simulation: bool = True):
        """
        Initialize FBME workflow with cloud simulation.
        
        Args:
            enable_simulation: Whether to enable cloud simulation
        """
        super().__init__()
        self.enable_simulation = enable_simulation
        self.simulation: Optional[CloudSimulation] = None
        self._last_run_start_ids = set()  # Track IDs of cloudlets completed before last run
        
        if enable_simulation:
            self._setup_cloud_infrastructure()
    
    def _setup_cloud_infrastructure(self):
        """Setup cloud infrastructure for simulation."""
        self.simulation = CloudSimulation()
        
        # Create datacenter with hosts
        datacenter_id = "dc1"
        hosts = [
            self.simulation.create_host(
                host_id=f"host_{i}",
                mips_per_pe=1000.0,  # 1000 MIPS per core
                num_pes=4,  # 4 cores per host
                ram=8192,  # 8 GB RAM
                storage=1000000,  # 1 TB storage
                bandwidth=10000  # 10 Gbps
            )
            for i in range(2)  # 2 hosts
        ]
        self.simulation.create_datacenter(datacenter_id, hosts)
        
        # Create VMs for different services
        # VM for message storage
        vm_storage = self.simulation.create_vm(
            vm_id="vm_storage",
            mips=2000.0,
            ram=2048,
            bandwidth=1000,
            storage=100000
        )
        self.simulation.allocate_vm_to_host("vm_storage", datacenter_id)
        
        # VM for encryption/decryption
        vm_crypto = self.simulation.create_vm(
            vm_id="vm_crypto",
            mips=3000.0,  # Higher MIPS for crypto operations
            ram=4096,
            bandwidth=2000,
            storage=50000
        )
        self.simulation.allocate_vm_to_host("vm_crypto", datacenter_id)
        
        # VM for moderation
        vm_moderation = self.simulation.create_vm(
            vm_id="vm_moderation",
            mips=1500.0,
            ram=1024,
            bandwidth=1000,
            storage=20000
        )
        self.simulation.allocate_vm_to_host("vm_moderation", datacenter_id)
        
        # Create network links
        # Sender to Cloud Server
        self.simulation.create_network_link(
            source="sender",
            destination="cloud_server",
            bandwidth=100,  # 100 Mbps
            latency=5.0  # 5 ms
        )
        
        # Cloud Server to Moderator
        self.simulation.create_network_link(
            source="cloud_server",
            destination="moderator",
            bandwidth=1000,  # 1 Gbps (internal)
            latency=1.0  # 1 ms
        )
        
        # Cloud Server to Receiver
        self.simulation.create_network_link(
            source="cloud_server",
            destination="receiver",
            bandwidth=100,  # 100 Mbps
            latency=5.0  # 5 ms
        )
    
    def _estimate_encryption_mi(self, message_size: int) -> int:
        """Estimate Million Instructions for encryption."""
        # Rough estimate: ~1000 MI per KB of data
        return max(1000, message_size * 10)
    
    def _estimate_decryption_mi(self, message_size: int) -> int:
        """Estimate Million Instructions for decryption."""
        # Similar to encryption
        return max(1000, message_size * 10)
    
    def _estimate_moderation_mi(self, message_size: int) -> int:
        """Estimate Million Instructions for moderation."""
        # Moderation is less CPU-intensive
        return max(500, message_size * 5)
    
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
        Send a message with cloud simulation.
        
        Overrides parent method to include simulation.
        """
        if not self.enable_simulation or not self.simulation:
            return super().send_message(
                sender_id, receiver_id, message, include_proof,
                sender_key_id, receiver_key_id
            )
        
        # Calculate network delay for sending
        message_size = len(message.encode('utf-8'))
        network_delay = self.simulation.calculate_network_delay(
            "sender", "cloud_server", message_size
        )
        
        # Create encryption cloudlet
        encryption_mi = self._estimate_encryption_mi(message_size)
        cloudlet_id = f"encrypt_{sender_id}_{receiver_id}_{int(time.time() * 1000)}"
        cloudlet = self.simulation.create_cloudlet(
            cloudlet_id=cloudlet_id,
            task_type=TaskType.ENCRYPT,
            length=encryption_mi,
            pes_required=1,
            ram_required=512,
            file_size=message_size,
            output_size=message_size + 256,  # Encrypted is larger
            metadata={
                'sender_id': sender_id,
                'receiver_id': receiver_id,
                'message_size': message_size
            }
        )
        
        # Submit to crypto VM
        self.simulation.submit_cloudlet(cloudlet_id, "vm_crypto")
        
        # Call parent method
        message_id = super().send_message(
            sender_id, receiver_id, message, include_proof,
            sender_key_id, receiver_key_id
        )
        
        # Create upload cloudlet (store in cloud)
        upload_mi = max(100, message_size * 2)  # Upload is less CPU-intensive
        upload_cloudlet_id = f"upload_{sender_id}_{receiver_id}_{int(time.time() * 1000)}"
        upload_cloudlet = self.simulation.create_cloudlet(
            cloudlet_id=upload_cloudlet_id,
            task_type=TaskType.STORE,
            length=upload_mi,
            pes_required=1,
            ram_required=256,
            file_size=message_size + 256,
            metadata={
                'sender_id': sender_id,
                'receiver_id': receiver_id,
                'message_id': message_id,
                'operation': 'upload'
            }
        )
        # Submit upload cloudlet after encryption completes (with delay)
        self.simulation.submit_cloudlet(upload_cloudlet_id, "vm_storage")
        
        return message_id
    
    def moderate_pending_messages(self) -> List:
        """
        Moderate messages with cloud simulation.
        
        Overrides parent method to include simulation.
        """
        if not self.enable_simulation or not self.simulation:
            return super().moderate_pending_messages()
        
        pending = self.cloud_server.get_pending_messages()
        reports = []
        
        for encrypted in pending:
            # Calculate message size
            message_size = len(encrypted.ciphertext) if hasattr(encrypted, 'ciphertext') else 1000
            
            # Create moderation cloudlet
            moderation_mi = self._estimate_moderation_mi(message_size)
            cloudlet_id = f"moderate_{int(time.time() * 1000)}"
            cloudlet = self.simulation.create_cloudlet(
                cloudlet_id=cloudlet_id,
                task_type=TaskType.MODERATE,
                length=moderation_mi,
                pes_required=1,
                ram_required=256,
                file_size=message_size,
                metadata={'encrypted_message_id': str(encrypted)}
            )
            
            # Submit to moderation VM
            self.simulation.submit_cloudlet(cloudlet_id, "vm_moderation")
        
        # Run simulation step
        self.simulation.step(0.1)
        
        # Call parent method
        reports = super().moderate_pending_messages()
        
        return reports
    
    def receive_messages(
        self,
        receiver_id: str,
        receiver_key_id: Optional[str] = None
    ) -> List:
        """
        Receive messages with cloud simulation.
        
        Overrides parent method to include simulation.
        """
        if not self.enable_simulation or not self.simulation:
            return super().receive_messages(receiver_id, receiver_key_id)
        
        # Get approved messages
        encrypted_messages = self.cloud_server.get_message_for_receiver(receiver_id)
        
        # Create download and decryption cloudlets
        for encrypted in encrypted_messages:
            message_size = len(encrypted.ciphertext) if hasattr(encrypted, 'ciphertext') else 1000
            
            # Create download cloudlet (download from cloud)
            download_mi = max(100, message_size * 2)  # Download is less CPU-intensive
            download_cloudlet_id = f"download_{receiver_id}_{int(time.time() * 1000)}"
            download_cloudlet = self.simulation.create_cloudlet(
                cloudlet_id=download_cloudlet_id,
                task_type=TaskType.FORWARD,
                length=download_mi,
                pes_required=1,
                ram_required=256,
                file_size=message_size,
                metadata={
                    'receiver_id': receiver_id,
                    'operation': 'download'
                }
            )
            # Submit download cloudlet first
            self.simulation.submit_cloudlet(download_cloudlet_id, "vm_storage")
            
            # Create decryption cloudlet (after download)
            decryption_mi = self._estimate_decryption_mi(message_size)
            cloudlet_id = f"decrypt_{receiver_id}_{int(time.time() * 1000)}"
            cloudlet = self.simulation.create_cloudlet(
                cloudlet_id=cloudlet_id,
                task_type=TaskType.DECRYPT,
                length=decryption_mi,
                pes_required=1,
                ram_required=512,
                file_size=message_size,
                metadata={'receiver_id': receiver_id}
            )
            
            # Submit to crypto VM
            self.simulation.submit_cloudlet(cloudlet_id, "vm_crypto")
        
        # Run simulation step
        self.simulation.step(0.1)
        
        # Call parent method
        decrypted_messages = super().receive_messages(receiver_id, receiver_key_id)
        
        return decrypted_messages
    
    def run_simulation(self, max_time: float = 1000.0, reset_completed: bool = False) -> Dict:
        """
        Run the cloud simulation.
        
        Args:
            max_time: Maximum simulation time (additional time, not absolute)
            reset_completed: If True, clear completed cloudlets before running
            
        Returns:
            Simulation statistics
        """
        if not self.enable_simulation or not self.simulation:
            return {}
        
        # Track starting point for this run - store IDs of already completed cloudlets
        start_completed_ids = set(cl.cloudlet_id for cl in self.simulation.completed_cloudlets)
        
        # Run simulation (continues from current simulation_time)
        stats = self.simulation.run(max_time=max_time, reset_completed=reset_completed)
        
        # Store the start IDs for this run (so we can show only newly completed)
        self._last_run_start_ids = start_completed_ids
        
        return stats
    
    def get_simulation_statistics(self) -> Dict:
        """Get cloud simulation statistics."""
        if not self.enable_simulation or not self.simulation:
            return {}
        
        return self.simulation.get_statistics()
    
    def get_cloudlet_results(self, only_recent: bool = False) -> List[Dict]:
        """
        Get results for all cloudlets.
        
        Args:
            only_recent: If True, return only cloudlets from the last simulation run
            
        Returns:
            List of cloudlet result dictionaries
        """
        if not self.enable_simulation or not self.simulation:
            return []
        
        if only_recent:
            return self.simulation.get_cloudlet_results(only_recent=True, start_completed_ids=self._last_run_start_ids)
        
        return self.simulation.get_cloudlet_results()

