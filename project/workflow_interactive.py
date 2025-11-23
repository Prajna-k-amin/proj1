"""
Interactive FBME Workflow with User Input

Allows users to configure and run the FBME workflow interactively.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from workflow_demo import FBMEWorkflowDemo


def get_int_input(prompt: str, default: int, min_val: int = 1, max_val: int = 100) -> int:
    """Get integer input with validation."""
    while True:
        try:
            value = input(f"{prompt} (default: {default}): ").strip()
            if not value:
                return default
            value = int(value)
            if min_val <= value <= max_val:
                return value
            else:
                print(f"Please enter a value between {min_val} and {max_val}")
        except ValueError:
            print("Please enter a valid number")


def get_bool_input(prompt: str, default: bool = True) -> bool:
    """Get boolean input."""
    default_str = "Y/n" if default else "y/N"
    while True:
        value = input(f"{prompt} ({default_str}): ").strip().lower()
        if not value:
            return default
        if value in ['y', 'yes']:
            return True
        if value in ['n', 'no']:
            return False
        print("Please enter 'y' or 'n'")


def print_workflow_diagram():
    """Print ASCII workflow diagram."""
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                    FBME WORKFLOW DIAGRAM                         ║
    ╠══════════════════════════════════════════════════════════════════╣
    ║                                                                  ║
    ║  1. CERTIFICATE AUTHORITY                                        ║
    ║     ┌─────────────┐                                              ║
    ║     │      CA     │                                              ║
    ║     └──────┬──────┘                                              ║
    ║            │                                                      ║
    ║            ├───► Issues Certificates                             ║
    ║            │                                                      ║
    ║  2. SENDERS ──────┐                                               ║
    ║     ┌──────┐      │                                               ║
    ║     │  S1  │      │                                               ║
    ║     │  S2  │      │                                               ║
    ║     │  ... │      │                                               ║
    ║     └──┬───┘      │                                               ║
    ║        │          │                                               ║
    ║        │ Encrypt  │                                               ║
    ║        ▼          │                                               ║
    ║  3. CLOUD SERVER  │                                               ║
    ║     ┌──────────┐  │                                               ║
    ║     │  Server  │◄─┘                                               ║
    ║     └────┬─────┘                                                  ║
    ║          │                                                        ║
    ║          │ Forwards to Moderator                                  ║
    ║          ▼                                                        ║
    ║  4. MODERATOR                                                     ║
    ║     ┌──────────┐                                                  ║
    ║     │  Judge   │                                                  ║
    ║     └────┬─────┘                                                  ║
    ║          │                                                        ║
    ║          │ Approves/Rejects                                       ║
    ║          ▼                                                        ║
    ║  5. RECEIVERS                                                     ║
    ║     ┌──────┐                                                      ║
    ║     │  R1  │                                                      ║
    ║     │  R2  │                                                      ║
    ║     │  ... │                                                      ║
    ║     └──────┘                                                      ║
    ║                                                                  ║
    ║  Features:                                                       ║
    ║  • RR-KDPKE Encryption (Receiver-specific)                      ║
    ║  • One-Time Signatures (Sender authenticity)                    ║
    ║  • NIZK Proofs (Content accountability)                          ║
    ║  • Moderation (Content review)                                  ║
    ║  • Deniability (Forge algorithm)                                ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)


def main():
    """Interactive main function."""
    print("=" * 70)
    print("  FBME - Franking Broadcast Matchmaking Encryption")
    print("  Interactive Workflow Configuration")
    print("=" * 70)
    
    print_workflow_diagram()
    
    print("\n" + "=" * 70)
    print("  Configuration")
    print("=" * 70)
    print()
    
    # Get configuration
    num_senders = get_int_input("Number of Senders", 3, 1, 20)
    num_receivers = get_int_input("Number of Receivers", 5, 1, 20)
    messages_per_pair = get_int_input("Messages per Sender-Receiver Pair", 2, 1, 10)
    
    print()
    run_benchmarks = get_bool_input("Run Performance Benchmarks?", True)
    
    if run_benchmarks:
        bench_receivers = get_int_input("Benchmark: Number of Receivers", 10, 1, 100)
        bench_iterations = get_int_input("Benchmark: Number of Iterations", 3, 1, 10)
    else:
        bench_receivers = 10
        bench_iterations = 3
    
    # Calculate total messages
    total_messages = num_senders * num_receivers * messages_per_pair
    
    print()
    print("=" * 70)
    print("  Configuration Summary")
    print("=" * 70)
    print(f"  Senders: {num_senders}")
    print(f"  Receivers: {num_receivers}")
    print(f"  Messages per pair: {messages_per_pair}")
    print(f"  Total messages: {total_messages}")
    if run_benchmarks:
        print(f"  Benchmark receivers: {bench_receivers}")
        print(f"  Benchmark iterations: {bench_iterations}")
    print("=" * 70)
    
    print()
    confirm = get_bool_input("Start workflow?", True)
    
    if not confirm:
        print("Workflow cancelled.")
        return
    
    print()
    print("=" * 70)
    print("  Starting Workflow...")
    print("=" * 70)
    
    # Run workflow
    demo = FBMEWorkflowDemo()
    demo.run_complete_workflow(
        num_senders=num_senders,
        num_receivers=num_receivers,
        messages_per_pair=messages_per_pair,
        benchmark_receivers=bench_receivers,
        benchmark_iterations=bench_iterations,
        run_benchmarks=run_benchmarks
    )
    
    print()
    print("=" * 70)
    print("  Workflow Complete!")
    print("=" * 70)
    print()
    print("Next steps:")
    print("  • Check workflow_results.json for detailed results")
    print("  • Run benchmarks separately: python benchmarks/benchmark.py")
    print("  • Generate plots: python benchmarks/plot_results.py")
    print("  • Start web UI: python ui/app.py")
    print()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nWorkflow interrupted by user.")
        sys.exit(0)


