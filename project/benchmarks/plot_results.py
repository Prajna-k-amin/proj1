"""
Plotting script for FBME benchmark results.

Generates graphs similar to the experimental results paper:
- Key generation computational cost
- Data sender/receiver/moderator side computational cost
- Storage overhead (keys, ciphertext, reports)
"""

import json
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

try:
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("matplotlib and numpy are required for plotting.")
    print("Install with: pip install matplotlib numpy")
    sys.exit(1)


def plot_key_generation(results_file: str = 'benchmarks/results.json'):
    """
    Plot (a): Key Generation computational cost.
    
    Shows bar chart for SKGen, RKGen, and JKGen.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    key_gen = data['key_generation']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    categories = ['SKGen', 'RKGen', 'JKGen']
    values = [key_gen.get('SKGen', 0), key_gen.get('RKGen', 0), key_gen.get('JKGen', 0)]
    colors = ['#1f77b4', '#2ca02c', '#ff7f0e']
    
    bars = ax.bar(categories, values, color=colors, alpha=0.7, edgecolor='black')
    
    ax.set_ylabel('Computational Cost (ms)', fontsize=12)
    ax.set_title('(a) Key Generation', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add value labels on bars
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.1f}',
                ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_a_key_generation.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_a_key_generation.png")
    plt.close()


def plot_sender_side(results_file: str = 'benchmarks/results.json'):
    """
    Plot (b): Data Sender Side computational cost.
    
    Shows line chart as number of receivers increases.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    sender_data = data['sender_side']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    receivers = sorted(sender_data.keys(), key=int)
    times = [sender_data[r] for r in receivers]
    
    ax.plot(receivers, times, 'r*-', linewidth=2, markersize=8, label='FBME')
    ax.set_xlabel('Number of Receivers', fontsize=12)
    ax.set_ylabel('Computational Cost (s)', fontsize=12)
    ax.set_title('(b) Data Sender Side', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(fontsize=10)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_b_sender_side.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_b_sender_side.png")
    plt.close()


def plot_receiver_side(results_file: str = 'benchmarks/results.json'):
    """
    Plot (c): Data Receiver Side computational cost.
    
    Shows line chart as number of messages increases.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    receiver_data = data['receiver_side']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    messages = sorted(receiver_data.keys(), key=int)
    times = [receiver_data[m] for m in messages]
    
    ax.plot(messages, times, 'r*-', linewidth=2, markersize=8, label='FBME')
    ax.set_xlabel('Number of Messages', fontsize=12)
    ax.set_ylabel('Computational Cost (s)', fontsize=12)
    ax.set_title('(c) Data Receiver Side', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_c_receiver_side.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_c_receiver_side.png")
    plt.close()


def plot_moderator_side(results_file: str = 'benchmarks/results.json'):
    """
    Plot (d): Moderator Side computational cost.
    
    Shows line chart as number of messages increases.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    moderator_data = data['moderator_side']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    messages = sorted(moderator_data.keys(), key=int)
    times = [moderator_data[m] for m in messages]
    
    ax.plot(messages, times, 'r*-', linewidth=2, markersize=8, label='FBME')
    ax.set_xlabel('Number of Messages', fontsize=12)
    ax.set_ylabel('Computational Cost (s)', fontsize=12)
    ax.set_title('(d) Moderator Side', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_d_moderator_side.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_d_moderator_side.png")
    plt.close()


def plot_key_storage(results_file: str = 'benchmarks/results.json'):
    """
    Plot (e): Keys storage overhead.
    
    Shows bar chart for SK, RK, and JK.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    key_storage = data['key_storage']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    categories = ['SK', 'RK', 'JK']
    values = [key_storage.get('SK', 0), key_storage.get('RK', 0), key_storage.get('JK', 0)]
    colors = ['#1f77b4', '#2ca02c', '#ff7f0e']
    
    bars = ax.bar(categories, values, color=colors, alpha=0.7, edgecolor='black')
    
    ax.set_ylabel('Storage Overhead (KB)', fontsize=12)
    ax.set_title('(e) Keys', fontsize=14, fontweight='bold')
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add value labels on bars
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.2f}',
                ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_e_key_storage.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_e_key_storage.png")
    plt.close()


def plot_ciphertext_storage(results_file: str = 'benchmarks/results.json'):
    """
    Plot (f): Ciphertext storage overhead.
    
    Shows line chart as number of receivers increases.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    ciphertext_data = data['ciphertext_storage']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    receivers = sorted(ciphertext_data.keys(), key=int)
    sizes = [ciphertext_data[r] for r in receivers]
    
    ax.plot(receivers, sizes, 'r*-', linewidth=2, markersize=8, label='FBME')
    ax.set_xlabel('Number of Receivers', fontsize=12)
    ax.set_ylabel('Storage Overhead (KB)', fontsize=12)
    ax.set_title('(f) Ciphertext', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_f_ciphertext_storage.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_f_ciphertext_storage.png")
    plt.close()


def plot_report_storage(results_file: str = 'benchmarks/results.json'):
    """
    Plot (g): Report storage overhead.
    
    Shows line chart as number of receivers increases.
    """
    with open(results_file, 'r') as f:
        data = json.load(f)
    
    report_data = data['report_storage']
    
    fig, ax = plt.subplots(figsize=(8, 6))
    
    receivers = sorted(report_data.keys(), key=int)
    sizes = [report_data[r] for r in receivers]
    
    ax.plot(receivers, sizes, 'r*-', linewidth=2, markersize=8, label='FBME')
    ax.set_xlabel('Number of Receivers', fontsize=12)
    ax.set_ylabel('Storage Overhead (KB)', fontsize=12)
    ax.set_title('(g) Report', fontsize=14, fontweight='bold')
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(fontsize=10)
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    plt.savefig('benchmarks/plot_g_report_storage.png', dpi=300, bbox_inches='tight')
    print("Saved: benchmarks/plot_g_report_storage.png")
    plt.close()


def plot_all(results_file: str = 'benchmarks/results.json'):
    """Generate all plots."""
    print("Generating all plots...")
    print()
    
    plot_key_generation(results_file)
    plot_sender_side(results_file)
    plot_receiver_side(results_file)
    plot_moderator_side(results_file)
    plot_key_storage(results_file)
    plot_ciphertext_storage(results_file)
    plot_report_storage(results_file)
    
    print()
    print("All plots generated successfully!")
    print("Check the 'benchmarks/' directory for PNG files.")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Plot FBME benchmark results')
    parser.add_argument('--results', default='benchmarks/results.json',
                       help='Path to results JSON file')
    parser.add_argument('--plot', choices=['all', 'a', 'b', 'c', 'd', 'e', 'f', 'g'],
                       default='all', help='Which plot to generate')
    
    args = parser.parse_args()
    
    if args.plot == 'all':
        plot_all(args.results)
    elif args.plot == 'a':
        plot_key_generation(args.results)
    elif args.plot == 'b':
        plot_sender_side(args.results)
    elif args.plot == 'c':
        plot_receiver_side(args.results)
    elif args.plot == 'd':
        plot_moderator_side(args.results)
    elif args.plot == 'e':
        plot_key_storage(args.results)
    elif args.plot == 'f':
        plot_ciphertext_storage(args.results)
    elif args.plot == 'g':
        plot_report_storage(args.results)



