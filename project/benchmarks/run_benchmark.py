"""
Quick script to run benchmarks and generate plots in one go.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from benchmarks.benchmark import FBMEBenchmark
from benchmarks.plot_results import plot_all
import json

def main():
    print("=" * 60)
    print("FBME Benchmarking and Plotting")
    print("=" * 60)
    print()
    
    # Run benchmarks
    print("Step 1: Running benchmarks...")
    print("(This may take a few minutes)")
    print()
    
    benchmark = FBMEBenchmark()
    results = benchmark.run_full_benchmark(
        receiver_counts=[10, 20, 30, 40, 50],
        iterations=3  # Reduce for faster runs, increase for more accuracy
    )
    
    # Save results
    results_file = Path(__file__).parent / 'results.json'
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to {results_file}")
    print()
    
    # Generate plots
    print("Step 2: Generating plots...")
    print()
    
    try:
        plot_all(str(results_file))
        print()
        print("=" * 60)
        print("Benchmarking complete!")
        print("=" * 60)
        print()
        print("Generated files:")
        print("  - benchmarks/results.json")
        print("  - benchmarks/plot_a_key_generation.png")
        print("  - benchmarks/plot_b_sender_side.png")
        print("  - benchmarks/plot_c_receiver_side.png")
        print("  - benchmarks/plot_d_moderator_side.png")
        print("  - benchmarks/plot_e_key_storage.png")
        print("  - benchmarks/plot_f_ciphertext_storage.png")
        print("  - benchmarks/plot_g_report_storage.png")
    except ImportError:
        print("ERROR: matplotlib and numpy are required for plotting.")
        print("Install with: pip install matplotlib numpy")
        print()
        print("Benchmark results saved, but plots could not be generated.")

if __name__ == '__main__':
    main()



