"""
CloudSim Plus-inspired Cloud Simulation for FBME System

This module provides cloud infrastructure simulation capabilities:
- Datacenters with hosts
- Virtual Machines (VMs) for message processing
- Cloudlets (tasks) for encryption/decryption operations
- Network delays and bandwidth modeling
- Resource allocation and scheduling
"""

from typing import Dict, List, Optional, Callable, Tuple
from dataclasses import dataclass, field
from enum import Enum
import time
import math


class TaskType(Enum):
    """Types of tasks in the cloud simulation."""
    ENCRYPT = "encrypt"
    DECRYPT = "decrypt"
    MODERATE = "moderate"
    STORE = "store"
    FORWARD = "forward"


class TaskStatus(Enum):
    """Status of a cloudlet/task."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class ProcessingElement:
    """Represents a CPU core/PE in a host."""
    mips: float  # Million Instructions Per Second
    utilization: float = 0.0  # Current utilization (0.0 to 1.0)
    current_task: Optional[str] = None


@dataclass
class Host:
    """Represents a physical host in a datacenter."""
    host_id: str
    ram: int  # RAM in MB
    storage: int  # Storage in MB
    bandwidth: int  # Bandwidth in Mbps
    pes: List[ProcessingElement]  # Processing Elements (CPU cores)
    vm_scheduler: str = "time_shared"  # VM scheduling policy
    
    def get_total_mips(self) -> float:
        """Get total MIPS capacity."""
        return sum(pe.mips for pe in self.pes)
    
    def get_available_mips(self) -> float:
        """Get available MIPS."""
        return sum(pe.mips * (1.0 - pe.utilization) for pe in self.pes)
    
    def get_ram_usage(self) -> int:
        """Get current RAM usage (simplified)."""
        return int(self.ram * 0.3)  # Assume 30% base usage
    
    def get_available_ram(self) -> int:
        """Get available RAM."""
        return self.ram - self.get_ram_usage()


@dataclass
class VirtualMachine:
    """Represents a VM in the cloud."""
    vm_id: str
    mips: float  # VM MIPS capacity
    ram: int  # RAM in MB
    bandwidth: int  # Bandwidth in Mbps
    storage: int  # Storage in MB
    host_id: Optional[str] = None
    status: str = "created"  # created, running, paused, destroyed
    current_cloudlets: List[str] = field(default_factory=list)
    
    def can_allocate(self, required_mips: float, required_ram: int) -> bool:
        """Check if VM can allocate resources."""
        if self.status != "running":
            return False
        # Estimate available MIPS (reduce by 10% per running cloudlet)
        available_mips = self.mips * max(0.1, 1.0 - len(self.current_cloudlets) * 0.1)
        return available_mips >= required_mips and self.ram >= required_ram


@dataclass
class Cloudlet:
    """Represents a task/cloudlet in the simulation."""
    cloudlet_id: str
    task_type: TaskType
    length: int  # Task length in MI (Million Instructions)
    pes_required: int = 1  # Number of PEs required
    ram_required: int = 100  # RAM required in MB
    file_size: int = 0  # Input file size in bytes
    output_size: int = 0  # Output file size in bytes
    vm_id: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    start_time: Optional[float] = None
    finish_time: Optional[float] = None
    execution_time: Optional[float] = None
    metadata: Dict = field(default_factory=dict)  # Additional metadata
    
    def calculate_execution_time(self, vm_mips: float) -> float:
        """Calculate execution time based on VM MIPS."""
        if vm_mips <= 0:
            return float('inf')
        return self.length / (vm_mips * self.pes_required)


@dataclass
class NetworkLink:
    """Represents a network link between entities."""
    source: str
    destination: str
    bandwidth: int  # Mbps
    latency: float  # ms
    current_usage: float = 0.0  # Current bandwidth usage (0.0 to 1.0)


class CloudSimulation:
    """
    CloudSim Plus-inspired simulation engine for FBME system.
    
    Simulates cloud infrastructure including:
    - Datacenters with hosts
    - Virtual Machines
    - Cloudlets (tasks)
    - Network topology
    - Resource scheduling
    """
    
    def __init__(self, simulation_time: float = 0.0):
        """
        Initialize the cloud simulation.
        
        Args:
            simulation_time: Initial simulation time
        """
        self.simulation_time = simulation_time
        self.datacenters: Dict[str, List[Host]] = {}
        self.vms: Dict[str, VirtualMachine] = {}
        self.cloudlets: Dict[str, Cloudlet] = {}
        self.network_links: Dict[str, NetworkLink] = {}
        self.cloudlet_queue: List[Tuple[float, str]] = []  # (priority, cloudlet_id)
        self.running_cloudlets: Dict[str, Cloudlet] = {}
        self.completed_cloudlets: List[Cloudlet] = []
        self.event_handlers: Dict[str, List[Callable]] = {}
        self.stats: Dict = {
            'total_cloudlets': 0,
            'completed_cloudlets': 0,
            'failed_cloudlets': 0,
            'total_execution_time': 0.0,
            'total_waiting_time': 0.0,
            'resource_utilization': {}
        }
    
    def create_datacenter(self, datacenter_id: str, hosts: List[Host]) -> str:
        """
        Create a datacenter with hosts.
        
        Args:
            datacenter_id: Datacenter identifier
            hosts: List of hosts in the datacenter
            
        Returns:
            Datacenter ID
        """
        self.datacenters[datacenter_id] = hosts
        return datacenter_id
    
    def create_host(
        self,
        host_id: str,
        mips_per_pe: float,
        num_pes: int,
        ram: int,
        storage: int,
        bandwidth: int
    ) -> Host:
        """
        Create a host with specified resources.
        
        Args:
            host_id: Host identifier
            mips_per_pe: MIPS per processing element
            num_pes: Number of processing elements
            ram: RAM in MB
            storage: Storage in MB
            bandwidth: Bandwidth in Mbps
            
        Returns:
            Host object
        """
        pes = [ProcessingElement(mips=mips_per_pe) for _ in range(num_pes)]
        host = Host(
            host_id=host_id,
            ram=ram,
            storage=storage,
            bandwidth=bandwidth,
            pes=pes
        )
        return host
    
    def create_vm(
        self,
        vm_id: str,
        mips: float,
        ram: int,
        bandwidth: int,
        storage: int,
        host_id: Optional[str] = None
    ) -> VirtualMachine:
        """
        Create a virtual machine.
        
        Args:
            vm_id: VM identifier
            mips: VM MIPS capacity
            ram: RAM in MB
            bandwidth: Bandwidth in Mbps
            storage: Storage in MB
            host_id: Optional host to allocate VM to
            
        Returns:
            VirtualMachine object
        """
        vm = VirtualMachine(
            vm_id=vm_id,
            mips=mips,
            ram=ram,
            bandwidth=bandwidth,
            storage=storage,
            host_id=host_id,
            status="created"
        )
        self.vms[vm_id] = vm
        return vm
    
    def allocate_vm_to_host(self, vm_id: str, datacenter_id: str) -> bool:
        """
        Allocate a VM to a host in a datacenter.
        
        Args:
            vm_id: VM identifier
            datacenter_id: Datacenter identifier
            
        Returns:
            True if successful
        """
        if vm_id not in self.vms:
            return False
        if datacenter_id not in self.datacenters:
            return False
        
        vm = self.vms[vm_id]
        hosts = self.datacenters[datacenter_id]
        
        # Find a host with sufficient resources
        for host in hosts:
            if (host.get_available_ram() >= vm.ram and
                host.get_available_mips() >= vm.mips):
                vm.host_id = host.host_id
                vm.status = "running"
                return True
        
        return False
    
    def create_cloudlet(
        self,
        cloudlet_id: str,
        task_type: TaskType,
        length: int,
        pes_required: int = 1,
        ram_required: int = 100,
        file_size: int = 0,
        output_size: int = 0,
        metadata: Optional[Dict] = None
    ) -> Cloudlet:
        """
        Create a cloudlet (task).
        
        Args:
            cloudlet_id: Cloudlet identifier
            task_type: Type of task
            length: Task length in MI
            pes_required: Number of PEs required
            ram_required: RAM required in MB
            file_size: Input file size in bytes
            output_size: Output file size in bytes
            metadata: Additional metadata
            
        Returns:
            Cloudlet object
        """
        cloudlet = Cloudlet(
            cloudlet_id=cloudlet_id,
            task_type=task_type,
            length=length,
            pes_required=pes_required,
            ram_required=ram_required,
            file_size=file_size,
            output_size=output_size,
            metadata=metadata or {}
        )
        self.cloudlets[cloudlet_id] = cloudlet
        self.stats['total_cloudlets'] += 1
        return cloudlet
    
    def submit_cloudlet(self, cloudlet_id: str, vm_id: str) -> bool:
        """
        Submit a cloudlet to a VM.
        
        Args:
            cloudlet_id: Cloudlet identifier
            vm_id: VM identifier
            
        Returns:
            True if successful
        """
        if cloudlet_id not in self.cloudlets:
            return False
        if vm_id not in self.vms:
            return False
        
        cloudlet = self.cloudlets[cloudlet_id]
        vm = self.vms[vm_id]
        
        # Check if VM can allocate resources
        required_mips = cloudlet.length / 1000.0  # Estimate
        if not vm.can_allocate(required_mips, cloudlet.ram_required):
            return False
        
        cloudlet.vm_id = vm_id
        cloudlet.status = TaskStatus.PENDING
        # Add to queue with current simulation time as priority
        self.cloudlet_queue.append((self.simulation_time, cloudlet_id))
        self.cloudlet_queue.sort()  # Sort by priority
        return True
    
    def create_network_link(
        self,
        source: str,
        destination: str,
        bandwidth: int,
        latency: float
    ) -> NetworkLink:
        """
        Create a network link between entities.
        
        Args:
            source: Source entity ID
            destination: Destination entity ID
            bandwidth: Bandwidth in Mbps
            latency: Latency in ms
            
        Returns:
            NetworkLink object
        """
        link_id = f"{source}->{destination}"
        link = NetworkLink(
            source=source,
            destination=destination,
            bandwidth=bandwidth,
            latency=latency
        )
        self.network_links[link_id] = link
        return link
    
    def calculate_network_delay(
        self,
        source: str,
        destination: str,
        data_size: int
    ) -> float:
        """
        Calculate network delay for data transfer.
        
        Args:
            source: Source entity ID
            destination: Destination entity ID
            data_size: Data size in bytes
            
        Returns:
            Delay in seconds
        """
        link_id = f"{source}->{destination}"
        if link_id not in self.network_links:
            # Default link
            bandwidth = 100  # Mbps
            latency = 10.0  # ms
        else:
            link = self.network_links[link_id]
            bandwidth = link.bandwidth
            latency = link.latency
        
        # Calculate transmission time
        data_size_mbits = (data_size * 8) / (1024 * 1024)  # Convert to Mbits
        transmission_time = data_size_mbits / bandwidth  # seconds
        total_delay = (latency / 1000.0) + transmission_time  # seconds
        
        return total_delay
    
    def process_cloudlet(self, cloudlet_id: str) -> bool:
        """
        Process a cloudlet on its assigned VM.
        
        Args:
            cloudlet_id: Cloudlet identifier
            
        Returns:
            True if successful
        """
        if cloudlet_id not in self.cloudlets:
            return False
        
        cloudlet = self.cloudlets[cloudlet_id]
        if cloudlet.vm_id is None:
            return False
        
        vm = self.vms[cloudlet.vm_id]
        
        # Calculate execution time
        execution_time = cloudlet.calculate_execution_time(vm.mips)
        
        # Update cloudlet status
        cloudlet.status = TaskStatus.RUNNING
        cloudlet.start_time = self.simulation_time
        cloudlet.finish_time = self.simulation_time + execution_time
        cloudlet.execution_time = execution_time
        
        # Update VM
        vm.current_cloudlets.append(cloudlet_id)
        self.running_cloudlets[cloudlet_id] = cloudlet
        
        # Update statistics
        self.stats['total_execution_time'] += execution_time
        
        return True
    
    def complete_cloudlet(self, cloudlet_id: str) -> bool:
        """
        Mark a cloudlet as completed.
        
        Args:
            cloudlet_id: Cloudlet identifier
            
        Returns:
            True if successful
        """
        if cloudlet_id not in self.cloudlets:
            return False
        
        cloudlet = self.cloudlets[cloudlet_id]
        
        if cloudlet.status != TaskStatus.RUNNING:
            return False
        
        cloudlet.status = TaskStatus.COMPLETED
        # Use the actual simulation time when completed (may differ slightly from predicted finish_time)
        actual_finish_time = self.simulation_time
        
        # Recalculate execution_time based on actual start and finish times for accuracy
        if cloudlet.start_time is not None:
            actual_execution_time = actual_finish_time - cloudlet.start_time
            cloudlet.finish_time = actual_finish_time
            cloudlet.execution_time = actual_execution_time
            
            # Update statistics: subtract old execution_time and add new one
            # (Note: This assumes execution_time was already added in process_cloudlet)
            # We'll recalculate total_execution_time from all completed cloudlets instead
        else:
            # Fallback: use predicted finish_time if start_time is missing
            cloudlet.finish_time = actual_finish_time
            if cloudlet.execution_time is None:
                cloudlet.execution_time = 0.0
        
        # Update VM
        if cloudlet.vm_id and cloudlet.vm_id in self.vms:
            vm = self.vms[cloudlet.vm_id]
            if cloudlet_id in vm.current_cloudlets:
                vm.current_cloudlets.remove(cloudlet_id)
        
        # Move to completed
        if cloudlet_id in self.running_cloudlets:
            del self.running_cloudlets[cloudlet_id]
        
        self.completed_cloudlets.append(cloudlet)
        self.stats['completed_cloudlets'] += 1
        
        return True
    
    def step(self, time_step: float = 0.1) -> bool:
        """
        Advance simulation by one time step.
        
        Args:
            time_step: Time step in seconds
            
        Returns:
            True if simulation should continue
        """
        self.simulation_time += time_step
        
        # Process running cloudlets - check if any should complete
        completed = []
        for cloudlet_id, cloudlet in list(self.running_cloudlets.items()):
            if cloudlet.finish_time and self.simulation_time >= cloudlet.finish_time:
                self.complete_cloudlet(cloudlet_id)
                completed.append(cloudlet_id)
        
        # Process queued cloudlets
        new_queue = []
        for priority, cloudlet_id in self.cloudlet_queue:
            if priority <= self.simulation_time:
                if cloudlet_id in self.cloudlets:
                    cloudlet = self.cloudlets[cloudlet_id]
                    if cloudlet.status == TaskStatus.PENDING:
                        if self.process_cloudlet(cloudlet_id):
                            # Successfully started processing
                            break
                        else:
                            # Can't process yet, re-queue
                            new_queue.append((self.simulation_time + 0.1, cloudlet_id))
                    else:
                        # Already processed
                        continue
                else:
                    # Cloudlet doesn't exist
                    continue
            else:
                # Not ready yet
                new_queue.append((priority, cloudlet_id))
        
        self.cloudlet_queue = new_queue
        self.cloudlet_queue.sort()  # Keep sorted
        
        return True
    
    def run(self, max_time: float = 1000.0, time_step: float = 0.1, reset_completed: bool = False) -> Dict:
        """
        Run the simulation.
        
        Args:
            max_time: Maximum simulation time
            time_step: Time step for simulation
            reset_completed: If True, clear completed cloudlets before running
            
        Returns:
            Simulation statistics
        """
        # Track starting point for this run - store IDs of already completed cloudlets
        start_completed_ids = set(cl.cloudlet_id for cl in self.completed_cloudlets)
        start_simulation_time = self.simulation_time
        
        if reset_completed:
            # Reset completed cloudlets if requested
            self.completed_cloudlets = []
            self.stats['completed_cloudlets'] = 0
            self.stats['total_execution_time'] = 0.0
        
        start_time = time.time()
        max_iterations = int(max_time / time_step) + 1  # Prevent infinite loops
        iteration = 0
        
        # Continue from current simulation time, don't reset it
        # max_time is additional time to run, not absolute time
        target_time = self.simulation_time + max_time
        
        while self.simulation_time < target_time and iteration < max_iterations:
            iteration += 1
            if not self.step(time_step):
                break
            
            # Check if all cloudlets are completed (early exit)
            # But only if we have cloudlets and they're all done
            pending_or_running = len(self.running_cloudlets) > 0 or len(self.cloudlet_queue) > 0
            if (self.stats['total_cloudlets'] > 0 and
                not pending_or_running and
                self.stats['completed_cloudlets'] + self.stats['failed_cloudlets'] >= 
                self.stats['total_cloudlets']):
                # All cloudlets completed, exit early
                break
        
        real_time = time.time() - start_time
        
        # Recalculate total_execution_time from actual completed cloudlets for accuracy
        actual_total_execution_time = sum(
            (cl.finish_time - cl.start_time) 
            for cl in self.completed_cloudlets 
            if cl.start_time is not None and cl.finish_time is not None
        )
        
        # Calculate final statistics
        self.stats['simulation_time'] = self.simulation_time
        self.stats['real_time'] = real_time
        self.stats['total_execution_time'] = actual_total_execution_time
        self.stats['average_execution_time'] = (
            actual_total_execution_time / self.stats['completed_cloudlets']
            if self.stats['completed_cloudlets'] > 0 else 0.0
        )
        
        return self.stats
    
    def get_statistics(self) -> Dict:
        """Get simulation statistics."""
        return self.stats.copy()
    
    def get_cloudlet_results(self, only_recent: bool = False, start_completed_ids: Optional[set] = None) -> List[Dict]:
        """
        Get results for all completed cloudlets.
        
        Args:
            only_recent: If True, return only cloudlets completed in the last run
            start_completed_ids: Set of cloudlet IDs that were completed before the run (used internally)
            
        Returns:
            List of cloudlet result dictionaries
        """
        cloudlets_to_process = self.completed_cloudlets
        
        # Filter to only new cloudlets if requested
        if only_recent and start_completed_ids is not None:
            cloudlets_to_process = [
                cl for cl in self.completed_cloudlets 
                if cl.cloudlet_id not in start_completed_ids
            ]
        
        results = []
        for cloudlet in cloudlets_to_process:
            # Calculate actual duration for verification
            actual_duration = None
            if cloudlet.start_time is not None and cloudlet.finish_time is not None:
                actual_duration = cloudlet.finish_time - cloudlet.start_time
            
            # Calculate CPU Cost (MIPS) = length / execution_time
            cpu_cost_mips = None
            if cloudlet.execution_time and cloudlet.execution_time > 0:
                cpu_cost_mips = cloudlet.length / cloudlet.execution_time
            
            # Get VM MIPS if available
            vm_mips = None
            if cloudlet.vm_id and cloudlet.vm_id in self.vms:
                vm_mips = self.vms[cloudlet.vm_id].mips
            
            results.append({
                'cloudlet_id': cloudlet.cloudlet_id,
                'task_type': cloudlet.task_type.value,
                'status': cloudlet.status.value.upper(),  # SUCCESS, FAILED, etc.
                'execution_time': cloudlet.execution_time,
                'start_time': cloudlet.start_time,
                'finish_time': cloudlet.finish_time,
                'actual_duration': actual_duration,  # For verification: finish_time - start_time
                'vm_id': cloudlet.vm_id,
                'cpu_cost_mips': cpu_cost_mips,  # CPU cost in MIPS
                'vm_mips': vm_mips,  # VM capacity in MIPS
                'length': cloudlet.length,  # Task length in MI (Million Instructions)
                'metadata': cloudlet.metadata
            })
        return results

