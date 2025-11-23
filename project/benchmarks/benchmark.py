"""
Benchmarking script for FBME performance evaluation.

Measures computational cost and storage overhead for:
- Key generation (SKGen, RKGen, JKGen)
- Data sender side operations
- Data receiver side operations
- Moderator side operations
- Storage overhead (keys, ciphertext, reports)
"""

import time
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from fbme.phase1_ca import CertificateAuthority
from fbme.phase2_sender import Sender
from fbme.phase3_receiver import Receiver
from fbme.phase4_moderator import Moderator
from fbme.phase6_integration import CloudServer
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
from typing import Dict, List, Tuple
import statistics


class FBMEBenchmark:
    """Benchmarking class for FBME performance evaluation."""
    
    def __init__(self):
        """Initialize the benchmark."""
        self.ca = CertificateAuthority()
        self.results = {}
    
    def benchmark_key_generation(self, iterations: int = 10) -> Dict[str, float]:
        """
        Benchmark key generation operations.
        
        Measures:
        - SKGen: Sender key generation
        - RKGen: Receiver key generation
        - JKGen: Judge/Moderator key generation
        
        Args:
            iterations: Number of iterations to average
            
        Returns:
            Dictionary with average times in milliseconds
        """
        print("Benchmarking key generation...")
        
        results = {
            'SKGen': [],
            'RKGen': [],
            'JKGen': []
        }
        
        # SKGen: Sender key generation
        for _ in range(iterations):
            start = time.perf_counter()
            # Generate sender key pair
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            # Issue certificate
            cert = self.ca.issue_certificate('test_sender', 'sender')
            end = time.perf_counter()
            results['SKGen'].append((end - start) * 1000)  # Convert to ms
        
        # RKGen: Receiver key generation
        for _ in range(iterations):
            start = time.perf_counter()
            # Generate receiver key pair
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            # Issue certificate
            cert = self.ca.issue_certificate('test_receiver', 'receiver')
            end = time.perf_counter()
            results['RKGen'].append((end - start) * 1000)  # Convert to ms
        
        # JKGen: Judge/Moderator key generation
        for _ in range(iterations):
            start = time.perf_counter()
            # Generate moderator key pair
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )
            # Issue certificate
            cert = self.ca.issue_certificate('test_judge', 'moderator')
            end = time.perf_counter()
            results['JKGen'].append((end - start) * 1000)  # Convert to ms
        
        # Calculate averages
        avg_results = {
            'SKGen': statistics.mean(results['SKGen']),
            'RKGen': statistics.mean(results['RKGen']),
            'JKGen': statistics.mean(results['JKGen'])
        }
        
        print(f"  SKGen: {avg_results['SKGen']:.2f} ms")
        print(f"  RKGen: {avg_results['RKGen']:.2f} ms")
        print(f"  JKGen: {avg_results['JKGen']:.2f} ms")
        
        return avg_results
    
    def benchmark_sender_side(self, num_receivers: int, message_size: int = 100) -> float:
        """
        Benchmark sender side operations (encryption).
        
        Args:
            num_receivers: Number of receivers to encrypt for
            message_size: Size of message in bytes
            
        Returns:
            Time in seconds
        """
        # Setup: Create sender and receivers
        sender_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        sender_private_key_pem = sender_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        # Get receiver public keys
        receiver_public_keys = {}
        for i in range(num_receivers):
            receiver_id = f'r{i}'
            cert = self.ca.issue_certificate(receiver_id, 'receiver')
            receiver_public_keys[receiver_id] = cert.public_key_pem
        
        sender = Sender('s1', sender_private_key_pem, receiver_public_keys)
        
        # Benchmark: Encrypt message for all receivers
        message = "x" * message_size
        start = time.perf_counter()
        
        for receiver_id in receiver_public_keys.keys():
            encrypted = sender.encrypt_message(message, receiver_id, include_signature=True)
        
        end = time.perf_counter()
        return end - start
    
    def benchmark_receiver_side(self, num_messages: int, message_size: int = 100) -> float:
        """
        Benchmark receiver side operations (decryption).
        
        Args:
            num_messages: Number of messages to decrypt
            message_size: Size of message in bytes
            
        Returns:
            Time in seconds
        """
        # Setup: Create sender and receiver
        sender_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        sender_private_key_pem = sender_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        receiver_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        receiver_private_key_pem = receiver_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        receiver_public_key = receiver_private_key.public_key()
        receiver_public_key_pem = receiver_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        sender = Sender('s1', sender_private_key_pem, {'r1': receiver_public_key_pem})
        receiver = Receiver('r1', receiver_private_key_pem, {'s1': sender.get_public_key_pem()})
        
        # Encrypt messages first
        message = "x" * message_size
        encrypted_messages = []
        for _ in range(num_messages):
            encrypted = sender.encrypt_message(message, 'r1', include_signature=True)
            encrypted_messages.append(encrypted)
        
        # Benchmark: Decrypt all messages
        start = time.perf_counter()
        
        for encrypted in encrypted_messages:
            decrypted = receiver.decrypt_message(encrypted, verify_signature=True)
        
        end = time.perf_counter()
        return end - start
    
    def benchmark_moderator_side(self, num_messages: int, message_size: int = 100) -> float:
        """
        Benchmark moderator side operations (moderation).
        
        Args:
            num_messages: Number of messages to moderate
            message_size: Size of message in bytes
            
        Returns:
            Time in seconds
        """
        # Setup: Create moderator, sender, and receiver
        moderator_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        moderator_private_key_pem = moderator_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        sender_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        sender_private_key_pem = sender_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        receiver_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        receiver_public_key = receiver_private_key.public_key()
        receiver_public_key_pem = receiver_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        moderator = Moderator('judge', moderator_private_key_pem)
        sender = Sender('s1', sender_private_key_pem, {'r1': receiver_public_key_pem})
        
        # Encrypt messages first
        message = "x" * message_size
        encrypted_messages = []
        for _ in range(num_messages):
            encrypted = sender.encrypt_message(message, 'r1', include_signature=True)
            encrypted_messages.append(encrypted)
        
        # Benchmark: Moderate all messages
        start = time.perf_counter()
        
        for encrypted in encrypted_messages:
            report = moderator.moderate_message(encrypted)
        
        end = time.perf_counter()
        return end - start
    
    def measure_key_storage(self) -> Dict[str, float]:
        """
        Measure storage overhead for keys.
        
        Returns:
            Dictionary with storage sizes in KB
        """
        # Generate keys and measure sizes
        sender_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        sender_cert = self.ca.issue_certificate('s1', 'sender')
        
        receiver_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        receiver_cert = self.ca.issue_certificate('r1', 'receiver')
        
        moderator_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        moderator_cert = self.ca.issue_certificate('judge', 'moderator')
        
        # Measure sizes
        sk_size = len(sender_cert.public_key_pem.encode('utf-8')) / 1024  # KB
        rk_size = len(receiver_cert.public_key_pem.encode('utf-8')) / 1024  # KB
        jk_size = len(moderator_cert.public_key_pem.encode('utf-8')) / 1024  # KB
        
        return {
            'SK': sk_size,
            'RK': rk_size,
            'JK': jk_size
        }
    
    def measure_ciphertext_storage(self, num_receivers: int, message_size: int = 100) -> float:
        """
        Measure ciphertext storage overhead.
        
        Args:
            num_receivers: Number of receivers
            message_size: Size of message in bytes
            
        Returns:
            Storage size in KB
        """
        sender_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        sender_private_key_pem = sender_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        receiver_public_keys = {}
        for i in range(num_receivers):
            receiver_id = f'r{i}'
            cert = self.ca.issue_certificate(receiver_id, 'receiver')
            receiver_public_keys[receiver_id] = cert.public_key_pem
        
        sender = Sender('s1', sender_private_key_pem, receiver_public_keys)
        message = "x" * message_size
        
        # Encrypt for one receiver and measure size
        encrypted = sender.encrypt_message(message, 'r1', include_signature=True)
        
        # Serialize and measure
        import json
        encrypted_dict = encrypted.to_dict()
        serialized = json.dumps(encrypted_dict)
        size_kb = len(serialized.encode('utf-8')) / 1024
        
        return size_kb
    
    def measure_report_storage(self, num_receivers: int) -> float:
        """
        Measure report storage overhead.
        
        Args:
            num_receivers: Number of receivers (for scaling)
            
        Returns:
            Storage size in KB
        """
        moderator_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        moderator_private_key_pem = moderator_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        sender_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        sender_private_key_pem = sender_private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        receiver_private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
            backend=default_backend()
        )
        receiver_public_key = receiver_private_key.public_key()
        receiver_public_key_pem = receiver_public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')
        
        moderator = Moderator('judge', moderator_private_key_pem)
        sender = Sender('s1', sender_private_key_pem, {'r1': receiver_public_key_pem})
        
        # Create and measure report
        encrypted = sender.encrypt_message("test message", 'r1', include_signature=True)
        report = moderator.moderate_message(encrypted)
        
        # Serialize and measure
        import json
        report_dict = report.to_dict()
        serialized = json.dumps(report_dict)
        size_kb = len(serialized.encode('utf-8')) / 1024
        
        return size_kb
    
    def run_full_benchmark(self, receiver_counts: List[int] = None, iterations: int = 5):
        """
        Run full benchmark suite.
        
        Args:
            receiver_counts: List of receiver counts to test (default: [10, 20, 30, 40, 50])
            iterations: Number of iterations for averaging
        """
        if receiver_counts is None:
            receiver_counts = [10, 20, 30, 40, 50]
        
        print("=" * 60)
        print("FBME Performance Benchmark")
        print("=" * 60)
        print()
        
        # 1. Key Generation
        key_gen_results = self.benchmark_key_generation(iterations=iterations)
        print()
        
        # 2. Sender Side (scales with receivers)
        print("Benchmarking sender side operations...")
        sender_results = {}
        for num_receivers in receiver_counts:
            times = []
            for _ in range(iterations):
                time_taken = self.benchmark_sender_side(num_receivers)
                times.append(time_taken)
            avg_time = statistics.mean(times)
            sender_results[num_receivers] = avg_time
            print(f"  {num_receivers} receivers: {avg_time:.3f} s")
        print()
        
        # 3. Receiver Side
        print("Benchmarking receiver side operations...")
        receiver_results = {}
        for num_receivers in receiver_counts:
            times = []
            for _ in range(iterations):
                time_taken = self.benchmark_receiver_side(num_receivers)
                times.append(time_taken)
            avg_time = statistics.mean(times)
            receiver_results[num_receivers] = avg_time
            print(f"  {num_receivers} messages: {avg_time:.3f} s")
        print()
        
        # 4. Moderator Side
        print("Benchmarking moderator side operations...")
        moderator_results = {}
        for num_receivers in receiver_counts:
            times = []
            for _ in range(iterations):
                time_taken = self.benchmark_moderator_side(num_receivers)
                times.append(time_taken)
            avg_time = statistics.mean(times)
            moderator_results[num_receivers] = avg_time
            print(f"  {num_receivers} messages: {avg_time:.3f} s")
        print()
        
        # 5. Storage Overhead
        print("Measuring storage overhead...")
        key_storage = self.measure_key_storage()
        print(f"  SK: {key_storage['SK']:.3f} KB")
        print(f"  RK: {key_storage['RK']:.3f} KB")
        print(f"  JK: {key_storage['JK']:.3f} KB")
        print()
        
        ciphertext_storage = {}
        for num_receivers in receiver_counts:
            size = self.measure_ciphertext_storage(num_receivers)
            ciphertext_storage[num_receivers] = size
            print(f"  Ciphertext ({num_receivers} receivers): {size:.3f} KB")
        print()
        
        report_storage = {}
        for num_receivers in receiver_counts:
            size = self.measure_report_storage(num_receivers)
            report_storage[num_receivers] = size
            print(f"  Report ({num_receivers} receivers): {size:.3f} KB")
        print()
        
        # Store results
        self.results = {
            'key_generation': key_gen_results,
            'sender_side': sender_results,
            'receiver_side': receiver_results,
            'moderator_side': moderator_results,
            'key_storage': key_storage,
            'ciphertext_storage': ciphertext_storage,
            'report_storage': report_storage
        }
        
        return self.results


if __name__ == '__main__':
    benchmark = FBMEBenchmark()
    results = benchmark.run_full_benchmark(receiver_counts=[10, 20, 30, 40, 50], iterations=3)
    
    # Save results to JSON
    import json
    with open('benchmarks/results.json', 'w') as f:
        json.dump(results, f, indent=2)
    print("Results saved to benchmarks/results.json")



