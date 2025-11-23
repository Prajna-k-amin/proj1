"""
Test timing accuracy in CloudSim simulation.
Ensures execution_time matches (finish_time - start_time).
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import pytest
from fbme.phase6_integration.cloudsim_simulation import (
    CloudSimulation, TaskType, TaskStatus
)


def test_cloudlet_timing_accuracy():
    """Test that execution_time matches (finish_time - start_time)."""
    sim = CloudSimulation()
    
    # Create datacenter and VM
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
    
    # Create and submit cloudlet
    cloudlet = sim.create_cloudlet(
        cloudlet_id="cl1",
        task_type=TaskType.ENCRYPT,
        length=10000,  # 10000 MI
        ram_required=512
    )
    sim.submit_cloudlet("cl1", "vm1")
    
    # Run simulation until cloudlet completes
    stats = sim.run(max_time=10.0, time_step=0.01)  # Small time step for accuracy
    
    # Get cloudlet results
    results = sim.get_cloudlet_results()
    
    assert len(results) > 0, "Cloudlet should have completed"
    
    for result in results:
        if result['start_time'] is not None and result['finish_time'] is not None:
            actual_duration = result['finish_time'] - result['start_time']
            reported_execution_time = result['execution_time']
            
            # Allow small floating point differences (0.1% tolerance)
            tolerance = max(0.001, reported_execution_time * 0.001)
            assert abs(actual_duration - reported_execution_time) < tolerance, \
                f"Execution time mismatch: actual={actual_duration:.4f}s, reported={reported_execution_time:.4f}s"
            
            print(f"✓ Cloudlet {result['cloudlet_id']}: "
                  f"start={result['start_time']:.4f}s, "
                  f"finish={result['finish_time']:.4f}s, "
                  f"duration={actual_duration:.4f}s, "
                  f"execution_time={reported_execution_time:.4f}s")


def test_multiple_cloudlets_timing():
    """Test timing accuracy with multiple cloudlets."""
    sim = CloudSimulation()
    
    # Setup infrastructure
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
    
    # Create multiple cloudlets
    for i in range(3):
        cloudlet = sim.create_cloudlet(
            cloudlet_id=f"cl{i+1}",
            task_type=TaskType.ENCRYPT,
            length=5000 + i * 2000,  # Different lengths
            ram_required=512
        )
        sim.submit_cloudlet(f"cl{i+1}", "vm1")
    
    # Run simulation with longer time to ensure all complete
    stats = sim.run(max_time=30.0, time_step=0.01)
    
    # Verify all completed (or at least some completed)
    completed = stats['completed_cloudlets']
    assert completed > 0, "At least some cloudlets should complete"
    print(f"Completed {completed} out of 3 cloudlets")
    
    # Check timing accuracy for each
    results = sim.get_cloudlet_results()
    total_actual_time = 0.0
    
    for result in results:
        if result['start_time'] is not None and result['finish_time'] is not None:
            actual_duration = result['finish_time'] - result['start_time']
            reported_execution_time = result['execution_time']
            
            tolerance = max(0.001, reported_execution_time * 0.001)
            assert abs(actual_duration - reported_execution_time) < tolerance, \
                f"Cloudlet {result['cloudlet_id']}: timing mismatch"
            
            total_actual_time += actual_duration
    
    # Verify total execution time matches sum of individual times
    total_reported_time = stats['total_execution_time']
    tolerance = max(0.01, total_reported_time * 0.01)
    assert abs(total_actual_time - total_reported_time) < tolerance, \
        f"Total execution time mismatch: actual={total_actual_time:.4f}s, reported={total_reported_time:.4f}s"
    
    print(f"✓ All cloudlets timing verified")
    print(f"  Total actual time: {total_actual_time:.4f}s")
    print(f"  Total reported time: {total_reported_time:.4f}s")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

