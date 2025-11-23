#!/usr/bin/env python3
"""
FBME Simulation Workflow System - Main Entry Point

This script provides a unified entry point for running the FBME system.
It can start the web UI, run workflows, or execute demos.

Usage:
    python run.py                    # Start web UI (default)
    python run.py --ui               # Start web UI
    python run.py --workflow         # Run command-line workflow
    python run.py --interactive      # Run interactive workflow
    python run.py --demo cloudsim    # Run CloudSim demo
    python run.py --demo phase6      # Run Phase 6 demo
    python run.py --help             # Show help
"""

import sys
import argparse
from pathlib import Path

# Ensure project root is in path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


def start_ui():
    """Start the Flask web UI."""
    try:
        from ui.app import app
        print("=" * 70)
        print("FBME Simulation Workflow System - Web UI")
        print("=" * 70)
        print()
        print("Starting Flask server...")
        print("Server will be available at: http://127.0.0.1:5000")
        print("Open your browser and navigate to the URL above")
        print()
        print("Press Ctrl+C to stop the server")
        print()
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    except ImportError as e:
        print(f"ERROR: Missing dependencies. {e}")
        print("Install with: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def run_workflow(senders=3, receivers=5, messages=2, no_benchmarks=False):
    """Run the command-line workflow."""
    try:
        from workflow_demo import FBMEWorkflowDemo
        demo = FBMEWorkflowDemo()
        demo.run(
            num_senders=senders,
            num_receivers=receivers,
            messages_per_pair=messages,
            run_benchmarks=not no_benchmarks,
            benchmark_receivers=10,
            benchmark_iterations=3
        )
    except ImportError as e:
        print(f"ERROR: Missing dependencies. {e}")
        print("Install with: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def run_interactive():
    """Run the interactive workflow."""
    try:
        from workflow_interactive import main
        main()
    except ImportError as e:
        print(f"ERROR: Missing dependencies. {e}")
        print("Install with: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def run_demo(demo_name):
    """Run a specific demo."""
    try:
        demo_map = {
            'cloudsim': 'demos/demo_cloudsim.py',
            'phase1': 'demos/demo_phase1_ca.py',
            'phase2': 'demos/demo_phase2_sender.py',
            'phase3': 'demos/demo_phase3_receiver.py',
            'phase4': 'demos/demo_phase4_moderator.py',
            'phase5': 'demos/demo_phase5_proofs.py',
            'phase6': 'demos/demo_phase6_integration.py',
        }
        
        if demo_name not in demo_map:
            print(f"ERROR: Unknown demo '{demo_name}'")
            print(f"Available demos: {', '.join(demo_map.keys())}")
            sys.exit(1)
        
        demo_file = project_root / demo_map[demo_name]
        if not demo_file.exists():
            print(f"ERROR: Demo file not found: {demo_file}")
            sys.exit(1)
        
        # Run the demo
        import subprocess
        result = subprocess.run([sys.executable, str(demo_file)], cwd=str(project_root))
        sys.exit(result.returncode)
        
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='FBME Simulation Workflow System - Main Entry Point',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py                    # Start web UI (default)
  python run.py --ui               # Start web UI
  python run.py --workflow         # Run workflow with defaults
  python run.py --workflow --senders 5 --receivers 10 --messages 3
  python run.py --interactive     # Run interactive workflow
  python run.py --demo cloudsim   # Run CloudSim demo
  python run.py --demo phase6     # Run Phase 6 integration demo
        """
    )
    
    parser.add_argument(
        '--ui',
        action='store_true',
        help='Start the web UI (default if no other option specified)'
    )
    
    parser.add_argument(
        '--workflow',
        action='store_true',
        help='Run the command-line workflow'
    )
    
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run the interactive workflow'
    )
    
    parser.add_argument(
        '--demo',
        type=str,
        metavar='NAME',
        help='Run a demo (cloudsim, phase1, phase2, phase3, phase4, phase5, phase6)'
    )
    
    parser.add_argument(
        '--senders',
        type=int,
        default=3,
        help='Number of senders (for --workflow, default: 3)'
    )
    
    parser.add_argument(
        '--receivers',
        type=int,
        default=5,
        help='Number of receivers (for --workflow, default: 5)'
    )
    
    parser.add_argument(
        '--messages',
        type=int,
        default=2,
        help='Messages per sender-receiver pair (for --workflow, default: 2)'
    )
    
    parser.add_argument(
        '--no-benchmarks',
        action='store_true',
        help='Skip benchmarks (for --workflow)'
    )
    
    args = parser.parse_args()
    
    # Determine what to run
    if args.demo:
        run_demo(args.demo)
    elif args.workflow:
        run_workflow(
            senders=args.senders,
            receivers=args.receivers,
            messages=args.messages,
            no_benchmarks=args.no_benchmarks
        )
    elif args.interactive:
        run_interactive()
    else:
        # Default: start UI
        start_ui()


if __name__ == '__main__':
    main()


