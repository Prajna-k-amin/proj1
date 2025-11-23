"""
Demo script for FBME with CloudSim Plus simulation.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase6_integration.cloudsim_workflow import FBMECloudSimWorkflow
import json


def main():
    """Run FBME workflow with CloudSim Plus simulation."""
    print("=" * 70)
    print("FBME with CloudSim Plus Simulation Demo")
    print("=" * 70)
    
    # Create workflow with simulation enabled
    workflow = FBMECloudSimWorkflow(enable_simulation=True)
    
    print("\n[Step 1] Initializing System...")
    workflow.setup_ca()
    sender = workflow.register_sender("sender1")
    receiver = workflow.register_receiver("receiver1")
    moderator = workflow.register_moderator("judge")
    print("✓ System initialized")
    
    print("\n[Step 2] Sending Messages...")
    message1 = "Hello, this is a test message!"
    message2 = "This is another message for testing."
    
    msg_id1 = workflow.send_message("sender1", "receiver1", message1)
    print(f"✓ Message 1 sent: {msg_id1[:16]}...")
    
    msg_id2 = workflow.send_message("sender1", "receiver1", message2)
    print(f"✓ Message 2 sent: {msg_id2[:16]}...")
    
    print("\n[Step 3] Running Cloud Simulation...")
    sim_stats = workflow.run_simulation(max_time=100.0)
    print(f"✓ Simulation completed")
    print(f"  - Simulation time: {sim_stats.get('simulation_time', 0):.2f}s")
    print(f"  - Real time: {sim_stats.get('real_time', 0):.2f}s")
    print(f"  - Completed cloudlets: {sim_stats.get('completed_cloudlets', 0)}")
    print(f"  - Average execution time: {sim_stats.get('average_execution_time', 0):.4f}s")
    
    print("\n[Step 4] Moderating Messages...")
    reports = workflow.moderate_pending_messages()
    print(f"✓ Moderated {len(reports)} messages")
    for report in reports:
        print(f"  - Decision: {report.decision.value}")
    
    print("\n[Step 5] Receiving Messages...")
    messages = workflow.receive_messages("receiver1")
    print(f"✓ Received {len(messages)} messages")
    for msg in messages:
        print(f"  - {msg.plaintext[:50]}...")
    
    print("\n[Step 6] Cloudlet Results...")
    cloudlet_results = workflow.get_cloudlet_results()
    print(f"✓ Total cloudlets: {len(cloudlet_results)}")
    for result in cloudlet_results[:5]:  # Show first 5
        print(f"  - {result['task_type']}: {result['execution_time']:.4f}s")
    
    print("\n[Step 7] Final Statistics...")
    stats = workflow.get_simulation_statistics()
    print(json.dumps(stats, indent=2))
    
    print("\n" + "=" * 70)
    print("Demo completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()


