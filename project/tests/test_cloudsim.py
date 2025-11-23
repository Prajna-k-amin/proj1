"""
Tests for CloudSim Plus integration with FBME workflow.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import pytest
from fbme.phase6_integration.cloudsim_simulation import (
    CloudSimulation, TaskType, TaskStatus, Host, VirtualMachine, Cloudlet
)
from fbme.phase6_integration.cloudsim_workflow import FBMECloudSimWorkflow


class TestCloudSimulation:
    """Test CloudSimulation class."""
    
    def test_create_simulation(self):
        """Test creating a simulation."""
        sim = CloudSimulation()
        assert sim.simulation_time == 0.0
        assert len(sim.vms) == 0
        assert len(sim.cloudlets) == 0
    
    def test_create_host(self):
        """Test creating a host."""
        sim = CloudSimulation()
        host = sim.create_host(
            host_id="host1",
            mips_per_pe=1000.0,
            num_pes=4,
            ram=8192,
            storage=1000000,
            bandwidth=10000
        )
        assert host.host_id == "host1"
        assert len(host.pes) == 4
        assert host.get_total_mips() == 4000.0
    
    def test_create_vm(self):
        """Test creating a VM."""
        sim = CloudSimulation()
        vm = sim.create_vm(
            vm_id="vm1",
            mips=2000.0,
            ram=2048,
            bandwidth=1000,
            storage=100000
        )
        assert vm.vm_id == "vm1"
        assert vm.mips == 2000.0
        assert vm.status == "created"
    
    def test_create_cloudlet(self):
        """Test creating a cloudlet."""
        sim = CloudSimulation()
        cloudlet = sim.create_cloudlet(
            cloudlet_id="cl1",
            task_type=TaskType.ENCRYPT,
            length=10000,
            pes_required=1,
            ram_required=512
        )
        assert cloudlet.cloudlet_id == "cl1"
        assert cloudlet.task_type == TaskType.ENCRYPT
        assert cloudlet.length == 10000
        assert cloudlet.status == TaskStatus.PENDING
    
    def test_allocate_vm_to_host(self):
        """Test allocating VM to host."""
        sim = CloudSimulation()
        datacenter_id = "dc1"
        hosts = [
            sim.create_host(
                host_id=f"host_{i}",
                mips_per_pe=1000.0,
                num_pes=4,
                ram=8192,
                storage=1000000,
                bandwidth=10000
            )
            for i in range(2)
        ]
        sim.create_datacenter(datacenter_id, hosts)
        
        vm = sim.create_vm(
            vm_id="vm1",
            mips=2000.0,
            ram=2048,
            bandwidth=1000,
            storage=100000
        )
        
        result = sim.allocate_vm_to_host("vm1", datacenter_id)
        assert result is True
        assert vm.status == "running"
        assert vm.host_id is not None
    
    def test_submit_cloudlet(self):
        """Test submitting cloudlet to VM."""
        sim = CloudSimulation()
        datacenter_id = "dc1"
        hosts = [
            sim.create_host(
                host_id="host1",
                mips_per_pe=1000.0,
                num_pes=4,
                ram=8192,
                storage=1000000,
                bandwidth=10000
            )
        ]
        sim.create_datacenter(datacenter_id, hosts)
        
        vm = sim.create_vm(
            vm_id="vm1",
            mips=2000.0,
            ram=2048,
            bandwidth=1000,
            storage=100000
        )
        sim.allocate_vm_to_host("vm1", datacenter_id)
        
        cloudlet = sim.create_cloudlet(
            cloudlet_id="cl1",
            task_type=TaskType.ENCRYPT,
            length=10000,
            ram_required=512
        )
        
        result = sim.submit_cloudlet("cl1", "vm1")
        assert result is True
        assert cloudlet.vm_id == "vm1"
        assert cloudlet.status == TaskStatus.PENDING
    
    def test_network_delay(self):
        """Test network delay calculation."""
        sim = CloudSimulation()
        sim.create_network_link(
            source="sender",
            destination="cloud_server",
            bandwidth=100,
            latency=5.0
        )
        
        delay = sim.calculate_network_delay("sender", "cloud_server", 1024)
        assert delay > 0
        assert isinstance(delay, float)
    
    def test_simulation_run(self):
        """Test running simulation."""
        sim = CloudSimulation()
        datacenter_id = "dc1"
        hosts = [
            sim.create_host(
                host_id="host1",
                mips_per_pe=1000.0,
                num_pes=4,
                ram=8192,
                storage=1000000,
                bandwidth=10000
            )
        ]
        sim.create_datacenter(datacenter_id, hosts)
        
        vm = sim.create_vm(
            vm_id="vm1",
            mips=2000.0,
            ram=2048,
            bandwidth=1000,
            storage=100000
        )
        sim.allocate_vm_to_host("vm1", datacenter_id)
        
        cloudlet = sim.create_cloudlet(
            cloudlet_id="cl1",
            task_type=TaskType.ENCRYPT,
            length=10000,
            ram_required=512
        )
        sim.submit_cloudlet("cl1", "vm1")
        
        stats = sim.run(max_time=10.0)
        assert stats['completed_cloudlets'] > 0
        assert stats['simulation_time'] > 0


class TestFBMECloudSimWorkflow:
    """Test FBMECloudSimWorkflow class."""
    
    def test_create_workflow_with_simulation(self):
        """Test creating workflow with simulation."""
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        assert workflow.enable_simulation is True
        assert workflow.simulation is not None
    
    def test_create_workflow_without_simulation(self):
        """Test creating workflow without simulation."""
        workflow = FBMECloudSimWorkflow(enable_simulation=False)
        assert workflow.enable_simulation is False
        assert workflow.simulation is None
    
    def test_send_message_with_simulation(self):
        """Test sending message with simulation."""
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        workflow.setup_ca()
        workflow.register_sender("sender1")
        workflow.register_receiver("receiver1")
        
        message_id = workflow.send_message("sender1", "receiver1", "Test message")
        assert message_id is not None
        assert len(message_id) > 0
        
        # Check that cloudlet was created
        stats = workflow.get_simulation_statistics()
        assert stats['total_cloudlets'] > 0
    
    def test_moderate_messages_with_simulation(self):
        """Test moderating messages with simulation."""
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        workflow.setup_ca()
        workflow.register_sender("sender1")
        workflow.register_receiver("receiver1")
        workflow.register_moderator("judge")
        
        workflow.send_message("sender1", "receiver1", "Test message")
        reports = workflow.moderate_pending_messages()
        
        assert len(reports) > 0
    
    def test_receive_messages_with_simulation(self):
        """Test receiving messages with simulation."""
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        workflow.setup_ca()
        workflow.register_sender("sender1")
        workflow.register_receiver("receiver1")
        workflow.register_moderator("judge")
        
        workflow.send_message("sender1", "receiver1", "Test message")
        workflow.moderate_pending_messages()
        
        messages = workflow.receive_messages("receiver1")
        assert len(messages) > 0
    
    def test_run_simulation(self):
        """Test running simulation."""
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        workflow.setup_ca()
        workflow.register_sender("sender1")
        workflow.register_receiver("receiver1")
        
        workflow.send_message("sender1", "receiver1", "Test message")
        
        stats = workflow.run_simulation(max_time=10.0)
        assert 'simulation_time' in stats
        assert 'completed_cloudlets' in stats
    
    def test_get_cloudlet_results(self):
        """Test getting cloudlet results."""
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        workflow.setup_ca()
        workflow.register_sender("sender1")
        workflow.register_receiver("receiver1")
        
        workflow.send_message("sender1", "receiver1", "Test message")
        workflow.run_simulation(max_time=10.0)
        
        results = workflow.get_cloudlet_results()
        assert isinstance(results, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


