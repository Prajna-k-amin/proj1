"""
Complete FBME Workflow Demonstration with Dynamic Inputs

This script demonstrates the entire FBME system workflow:
1. Certificate Authority setup
2. Sender encryption
3. Cloud Server storage
4. Moderator review
5. Receiver decryption
6. Performance benchmarking
7. Visualization

All parameters are configurable for dynamic testing.
"""

import sys
from pathlib import Path
import time
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase6_integration import FBMEWorkflow
from fbme.phase4_moderator import ModerationDecision
from benchmarks.benchmark import FBMEBenchmark
import statistics


class FBMEWorkflowDemo:
    """Complete FBME workflow demonstration with dynamic inputs."""
    
    def __init__(self):
        """Initialize the workflow demo."""
        self.workflow = FBMEWorkflow()
        self.results = {
            'timings': {},
            'messages': [],
            'benchmarks': {}
        }
    
    def print_header(self, title: str):
        """Print a formatted header."""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70)
    
    def print_step(self, step_num: int, description: str):
        """Print a step header."""
        print(f"\n[Step {step_num}] {description}")
        print("-" * 70)
    
    def step1_initialize_system(self, num_senders: int = 3, num_receivers: int = 5):
        """
        Step 1: Initialize the FBME system.
        
        Args:
            num_senders: Number of senders to create
            num_receivers: Number of receivers to create
        """
        self.print_step(1, f"Initializing System: {num_senders} Senders, {num_receivers} Receivers")
        
        start_time = time.time()
        
        # Register senders
        sender_ids = []
        for i in range(1, num_senders + 1):
            sender_id = f's{i}'
            self.workflow.register_sender(sender_id)
            sender_ids.append(sender_id)
            print(f"  ✓ Registered Sender: {sender_id}")
        
        # Register receivers
        receiver_ids = []
        for i in range(1, num_receivers + 1):
            receiver_id = f'r{i}'
            self.workflow.register_receiver(receiver_id)
            receiver_ids.append(receiver_id)
            print(f"  ✓ Registered Receiver: {receiver_id}")
        
        # Register moderator
        self.workflow.register_moderator('judge')
        print(f"  ✓ Registered Moderator: judge")
        
        elapsed = time.time() - start_time
        
        self.results['timings']['initialization'] = elapsed
        print(f"\n  Initialization Time: {elapsed*1000:.2f} ms")
        
        return sender_ids, receiver_ids
    
    def step2_send_messages(
        self, 
        sender_ids: list, 
        receiver_ids: list, 
        messages_per_pair: int = 2,
        message_templates: list = None
    ):
        """
        Step 2: Send encrypted messages.
        
        Args:
            sender_ids: List of sender IDs
            receiver_ids: List of receiver IDs
            messages_per_pair: Number of messages per sender-receiver pair
            message_templates: Optional list of message templates
        """
        self.print_step(2, f"Sending Messages ({messages_per_pair} per sender-receiver pair)")
        
        if message_templates is None:
            message_templates = [
                "Hello! This is a test message.",
                "Important: Please review this document.",
                "Confidential information for your eyes only.",
                "Meeting scheduled for tomorrow at 3 PM.",
                "Status update: Project is on track."
            ]
        
        start_time = time.time()
        message_count = 0
        
        for sender_id in sender_ids:
            for receiver_id in receiver_ids:
                for i in range(messages_per_pair):
                    # Select message template (cycle through)
                    message = message_templates[message_count % len(message_templates)]
                    message_count += 1
                    
                    # Add dynamic content
                    full_message = f"{message} [Message #{message_count} from {sender_id} to {receiver_id}]"
                    
                    msg_start = time.time()
                    message_id = self.workflow.send_message(
                        sender_id, 
                        receiver_id, 
                        full_message,
                        include_proof=True
                    )
                    msg_elapsed = time.time() - msg_start
                    
                    self.results['messages'].append({
                        'message_id': message_id,
                        'sender_id': sender_id,
                        'receiver_id': receiver_id,
                        'message': full_message,
                        'encryption_time_ms': msg_elapsed * 1000
                    })
                    
                    print(f"  ✓ {sender_id} → {receiver_id}: Message #{i+1} (ID: {message_id[:16]}..., {msg_elapsed*1000:.2f}ms)")
        
        total_elapsed = time.time() - start_time
        self.results['timings']['message_sending'] = total_elapsed
        
        print(f"\n  Total Messages Sent: {len(self.results['messages'])}")
        print(f"  Total Time: {total_elapsed:.3f} s")
        print(f"  Average per Message: {(total_elapsed/len(self.results['messages']))*1000:.2f} ms")
    
    def step3_moderate_messages(self):
        """Step 3: Moderate all pending messages."""
        self.print_step(3, "Moderating Messages")
        
        start_time = time.time()
        
        reports = self.workflow.moderate_pending_messages()
        
        elapsed = time.time() - start_time
        self.results['timings']['moderation'] = elapsed
        
        # Count decisions
        decisions = {}
        for report in reports:
            decision = report.decision.value
            decisions[decision] = decisions.get(decision, 0) + 1
        
        print(f"  ✓ Moderated {len(reports)} messages in {elapsed*1000:.2f} ms")
        print(f"\n  Moderation Decisions:")
        for decision, count in decisions.items():
            print(f"    - {decision.upper()}: {count}")
        
        # Show sample reports
        print(f"\n  Sample Reports:")
        for i, report in enumerate(reports[:3], 1):
            print(f"    {i}. Message {report.message_id[:16]}...")
            print(f"       {report.sender_id} → {report.receiver_id}: {report.decision.value.upper()}")
            print(f"       Reason: {report.reason}")
        
        if len(reports) > 3:
            print(f"    ... and {len(reports) - 3} more")
        
        return reports
    
    def step4_receive_messages(self, receiver_ids: list):
        """
        Step 4: Receive and decrypt messages.
        
        Args:
            receiver_ids: List of receiver IDs
        """
        self.print_step(4, "Receiving and Decrypting Messages")
        
        total_messages = 0
        successful_decryptions = 0
        valid_signatures = 0
        
        for receiver_id in receiver_ids:
            start_time = time.time()
            
            messages = self.workflow.receive_messages(receiver_id)
            
            elapsed = time.time() - start_time
            
            total_messages += len(messages)
            for msg in messages:
                if msg.decryption_successful:
                    successful_decryptions += 1
                if msg.signature_valid:
                    valid_signatures += 1
            
            if messages:
                print(f"\n  Receiver {receiver_id}:")
                print(f"    ✓ Received {len(messages)} messages in {elapsed*1000:.2f} ms")
                print(f"    Sample messages:")
                for i, msg in enumerate(messages[:2], 1):
                    status = "✓" if msg.decryption_successful else "✗"
                    sig_status = "✓" if msg.signature_valid else "✗"
                    print(f"      {i}. From {msg.sender_id}: {msg.plaintext[:50]}...")
                    print(f"         Decryption: {status} | Signature: {sig_status}")
                if len(messages) > 2:
                    print(f"      ... and {len(messages) - 2} more")
        
        self.results['timings']['message_receiving'] = elapsed
        
        print(f"\n  Summary:")
        print(f"    Total Messages Received: {total_messages}")
        print(f"    Successful Decryptions: {successful_decryptions}/{total_messages}")
        print(f"    Valid Signatures: {valid_signatures}/{total_messages}")
    
    def step5_benchmark_performance(
        self, 
        num_receivers: int = 10, 
        iterations: int = 3,
        test_types: list = None
    ):
        """
        Step 5: Benchmark system performance.
        
        Args:
            num_receivers: Number of receivers for benchmark
            iterations: Number of iterations
            test_types: List of test types to run
        """
        if test_types is None:
            test_types = ['key_gen', 'sender', 'receiver', 'moderator']
        
        self.print_step(5, f"Performance Benchmarking ({iterations} iterations)")
        
        benchmark = FBMEBenchmark()
        benchmark_results = {}
        
        if 'key_gen' in test_types:
            print("\n  Testing Key Generation...")
            start = time.time()
            key_results = benchmark.benchmark_key_generation(iterations=iterations)
            elapsed = time.time() - start
            benchmark_results['key_generation'] = {
                'results': key_results,
                'test_time': elapsed
            }
            print(f"    SKGen: {key_results['SKGen']:.2f} ms")
            print(f"    RKGen: {key_results['RKGen']:.2f} ms")
            print(f"    JKGen: {key_results['JKGen']:.2f} ms")
            print(f"    Test Time: {elapsed:.2f} s")
        
        if 'sender' in test_types:
            print(f"\n  Testing Sender Side ({num_receivers} receivers)...")
            times = []
            for _ in range(iterations):
                time_taken = benchmark.benchmark_sender_side(num_receivers)
                times.append(time_taken)
            avg_time = statistics.mean(times)
            benchmark_results['sender_side'] = {
                'num_receivers': num_receivers,
                'avg_time_seconds': avg_time,
                'avg_time_ms': avg_time * 1000,
                'iterations': iterations
            }
            print(f"    Average Time: {avg_time*1000:.2f} ms ({avg_time:.4f} s)")
        
        if 'receiver' in test_types:
            print(f"\n  Testing Receiver Side ({num_receivers} messages)...")
            times = []
            for _ in range(iterations):
                time_taken = benchmark.benchmark_receiver_side(num_receivers)
                times.append(time_taken)
            avg_time = statistics.mean(times)
            benchmark_results['receiver_side'] = {
                'num_messages': num_receivers,
                'avg_time_seconds': avg_time,
                'avg_time_ms': avg_time * 1000,
                'iterations': iterations
            }
            print(f"    Average Time: {avg_time*1000:.2f} ms ({avg_time:.4f} s)")
        
        if 'moderator' in test_types:
            print(f"\n  Testing Moderator Side ({num_receivers} messages)...")
            times = []
            for _ in range(iterations):
                time_taken = benchmark.benchmark_moderator_side(num_receivers)
                times.append(time_taken)
            avg_time = statistics.mean(times)
            benchmark_results['moderator_side'] = {
                'num_messages': num_receivers,
                'avg_time_seconds': avg_time,
                'avg_time_ms': avg_time * 1000,
                'iterations': iterations
            }
            print(f"    Average Time: {avg_time*1000:.2f} ms ({avg_time:.4f} s)")
        
        self.results['benchmarks'] = benchmark_results
    
    def step6_system_status(self):
        """Step 6: Display system status."""
        self.print_step(6, "System Status Summary")
        
        status = self.workflow.get_system_status()
        
        print(f"\n  Certificate Authority:")
        print(f"    Certificates Issued: {status['ca']['certificates_issued']}")
        
        print(f"\n  Cloud Server:")
        cs = status['cloud_server']
        print(f"    Total Messages: {cs['total_messages']}")
        print(f"    Pending Moderation: {cs['pending_moderation']}")
        print(f"    Moderated: {cs['moderated']}")
        print(f"    Approved: {cs['approved']}")
        print(f"    Rejected: {cs['rejected']}")
        print(f"    Flagged: {cs['flagged']}")
        print(f"    Delivered: {cs['delivered']}")
        
        print(f"\n  Entities:")
        entities = status['entities']
        print(f"    Senders: {', '.join(entities['senders'])}")
        print(f"    Receivers: {', '.join(entities['receivers'])}")
        print(f"    Moderator: {entities['moderator']}")
    
    def step7_performance_summary(self):
        """Step 7: Display performance summary."""
        self.print_step(7, "Performance Summary")
        
        print(f"\n  Workflow Timings:")
        timings = self.results['timings']
        for operation, duration in timings.items():
            print(f"    {operation.replace('_', ' ').title()}: {duration*1000:.2f} ms")
        
        if self.results['messages']:
            encryption_times = [msg['encryption_time_ms'] for msg in self.results['messages']]
            avg_encryption = statistics.mean(encryption_times)
            print(f"\n  Message Encryption:")
            print(f"    Total Messages: {len(self.results['messages'])}")
            print(f"    Average Time: {avg_encryption:.2f} ms")
            print(f"    Min: {min(encryption_times):.2f} ms")
            print(f"    Max: {max(encryption_times):.2f} ms")
        
        if self.results['benchmarks']:
            print(f"\n  Benchmark Results:")
            for test_name, test_data in self.results['benchmarks'].items():
                if 'avg_time_ms' in test_data:
                    print(f"    {test_name.replace('_', ' ').title()}: {test_data['avg_time_ms']:.2f} ms")
                elif 'results' in test_data:
                    kg = test_data['results']
                    print(f"    {test_name.replace('_', ' ').title()}:")
                    print(f"      SKGen: {kg.get('SKGen', 0):.2f} ms")
                    print(f"      RKGen: {kg.get('RKGen', 0):.2f} ms")
                    print(f"      JKGen: {kg.get('JKGen', 0):.2f} ms")
    
    def save_results(self, filename: str = 'workflow_results.json'):
        """Save results to JSON file."""
        output = {
            'timestamp': datetime.now().isoformat(),
            'timings': {k: v * 1000 for k, v in self.results['timings'].items()},  # Convert to ms
            'message_count': len(self.results['messages']),
            'benchmarks': self.results['benchmarks']
        }
        
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n  Results saved to: {filename}")
    
    def run_complete_workflow(
        self,
        num_senders: int = 3,
        num_receivers: int = 5,
        messages_per_pair: int = 2,
        benchmark_receivers: int = 10,
        benchmark_iterations: int = 3,
        run_benchmarks: bool = True
    ):
        """
        Run the complete FBME workflow.
        
        Args:
            num_senders: Number of senders
            num_receivers: Number of receivers
            messages_per_pair: Messages per sender-receiver pair
            benchmark_receivers: Number of receivers for benchmarks
            benchmark_iterations: Number of benchmark iterations
            run_benchmarks: Whether to run performance benchmarks
        """
        self.print_header("FBME Complete Workflow Demonstration")
        print(f"\nConfiguration:")
        print(f"  Senders: {num_senders}")
        print(f"  Receivers: {num_receivers}")
        print(f"  Messages per pair: {messages_per_pair}")
        print(f"  Total messages: {num_senders * num_receivers * messages_per_pair}")
        if run_benchmarks:
            print(f"  Benchmark receivers: {benchmark_receivers}")
            print(f"  Benchmark iterations: {benchmark_iterations}")
        
        overall_start = time.time()
        
        # Step 1: Initialize
        sender_ids, receiver_ids = self.step1_initialize_system(num_senders, num_receivers)
        
        # Step 2: Send messages
        self.step2_send_messages(sender_ids, receiver_ids, messages_per_pair)
        
        # Step 3: Moderate
        self.step3_moderate_messages()
        
        # Step 4: Receive
        self.step4_receive_messages(receiver_ids)
        
        # Step 5: Benchmarks (optional)
        if run_benchmarks:
            self.step5_benchmark_performance(
                num_receivers=benchmark_receivers,
                iterations=benchmark_iterations
            )
        
        # Step 6: Status
        self.step6_system_status()
        
        # Step 7: Summary
        self.step7_performance_summary()
        
        overall_elapsed = time.time() - overall_start
        
        self.print_header("Workflow Complete")
        print(f"\n  Total Workflow Time: {overall_elapsed:.3f} s ({overall_elapsed*1000:.2f} ms)")
        print(f"  Messages Processed: {len(self.results['messages'])}")
        print(f"  Average Time per Message: {(overall_elapsed/len(self.results['messages']))*1000:.2f} ms")
        
        # Save results
        self.save_results()
        
        return self.results


def main():
    """Main function with configurable parameters."""
    import argparse
    
    parser = argparse.ArgumentParser(description='FBME Complete Workflow Demonstration')
    parser.add_argument('--senders', type=int, default=3, help='Number of senders (default: 3)')
    parser.add_argument('--receivers', type=int, default=5, help='Number of receivers (default: 5)')
    parser.add_argument('--messages', type=int, default=2, help='Messages per sender-receiver pair (default: 2)')
    parser.add_argument('--bench-receivers', type=int, default=10, help='Receivers for benchmark (default: 10)')
    parser.add_argument('--bench-iterations', type=int, default=3, help='Benchmark iterations (default: 3)')
    parser.add_argument('--no-benchmarks', action='store_true', help='Skip performance benchmarks')
    
    args = parser.parse_args()
    
    demo = FBMEWorkflowDemo()
    demo.run_complete_workflow(
        num_senders=args.senders,
        num_receivers=args.receivers,
        messages_per_pair=args.messages,
        benchmark_receivers=args.bench_receivers,
        benchmark_iterations=args.bench_iterations,
        run_benchmarks=not args.no_benchmarks
    )


if __name__ == '__main__':
    main()


