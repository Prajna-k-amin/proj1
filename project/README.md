# FBME Simulation Workflow System

A complete implementation of the FBME (Franking Broadcast Matchmaking Encryption) system with CloudSim Plus cloud infrastructure simulation. This system provides secure communication, content moderation, and performance evaluation through simulated cloud environments.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Methods](#usage-methods)
- [CloudSim Plus Integration](#cloudsim-plus-integration)
- [Web UI](#web-ui)
- [Performance Analysis](#performance-analysis)
- [Project Structure](#project-structure)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

The FBME system is a secure communication and content moderation platform that combines:

- **RR-KDPKE Encryption**: Receiver-specific encryption for confidentiality
- **One-Time Signatures**: Sender authenticity verification
- **NIZK Proofs**: Franking proofs for content accountability
- **CloudSim Plus Simulation**: Cloud infrastructure simulation for performance evaluation
- **Interactive Web UI**: Browser-based interface for system interaction


Every MBAC operation (encrypt, upload, download, moderate, judge) is simulated as a cloudlet running on virtual machines in a simulated cloud infrastructure.

## 🏗️ Architecture

### FBME Components

```
fbme/
├── phase1_ca/          # Certificate Authority - Issues certificates
├── phase2_sender/      # Sender - RR-KDPKE encryption
├── phase3_receiver/    # Receiver - Decryption and verification
├── phase4_moderator/   # Moderator/Judge - Content moderation
├── phase5_proofs/      # NIZK proofs and one-time signatures
└── phase6_integration/ # Full system integration + CloudSim Plus
    ├── workflow.py              # FBMEWorkflow orchestrator
    ├── cloudsim_workflow.py     # FBMECloudSimWorkflow with simulation
    ├── cloudsim_simulation.py   # CloudSim Plus simulation engine
    └── cloud_server.py          # Cloud message storage
```

### CloudSim Plus Infrastructure

```
Datacenter (dc1)
├── Host 1 (4 cores @ 1000 MIPS, 8GB RAM, 10Gbps)
│   ├── VM: vm_crypto (3000 MIPS, 4GB RAM) - Encryption/Decryption
│   └── VM: vm_storage (2000 MIPS, 2GB RAM) - Storage operations
└── Host 2 (4 cores @ 1000 MIPS, 8GB RAM, 10Gbps)
    └── VM: vm_moderation (2500 MIPS, 3GB RAM) - Content moderation

Network Links:
├── sender → cloud_server (100 Mbps, 5ms latency)
├── cloud_server → moderator (1000 Mbps, 1ms latency)
└── cloud_server → receiver (100 Mbps, 5ms latency)
```

### MBAC Operations as Cloudlets

| Operation | Cloudlet Type | VM Assignment | Description |
|-----------|--------------|---------------|-------------|
| Sender Encryption | `ENCRYPT` | `vm_crypto` | Encrypts message using RR-KDPKE |
| Upload to Cloud | `STORE` | `vm_storage` | Stores encrypted message in cloud |
| Moderator Judge | `MODERATE` | `vm_moderation` | Reviews and moderates content |
| Download from Cloud | `FORWARD` | `vm_storage` | Retrieves message from cloud |
| Receiver Decryption | `DECRYPT` | `vm_crypto` | Decrypts message for receiver |

## ✨ Features

### Core FBME Features
- ✅ Certificate Authority for key management
- ✅ Receiver-specific encryption (RR-KDPKE)
- ✅ One-time signature generation and verification
- ✅ NIZK proofs for franking
- ✅ Encrypted content moderation
- ✅ Complete end-to-end workflow

### CloudSim Plus Features
- ✅ Cloud infrastructure simulation (datacenters, hosts, VMs)
- ✅ Cloudlet-based task execution
- ✅ Network delay and bandwidth modeling
- ✅ Resource utilization tracking
- ✅ Performance metrics collection
- ✅ Real-time simulation execution

### Web UI Features
- ✅ Interactive browser interface
- ✅ Real-time system status
- ✅ Message sending and receiving
- ✅ Content moderation interface
- ✅ CloudSim Plus simulation control
- ✅ Cloudlet execution results display

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or navigate to the project directory:**
```bash
cd /path/to/project
```

2. **Create a virtual environment (recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

Or install in editable mode:
```bash
pip install -e .
```

### Required Packages

- `flask` - Web framework for UI
- `cryptography` - Cryptographic operations
- `matplotlib` - Performance graph generation
- `numpy` - Numerical operations
- `pytest` - Testing framework

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

### Run the System

**Option 1: Web UI (Recommended)**
```bash
python run.py
# or
python run.py --ui
```
Then open: `http://127.0.0.1:5000`


## 📖 Usage Methods

### 1. Web UI (`ui/app.py`)

The web interface provides an interactive way to use the FBME system:

**Start the server:**
```bash
python ui/app.py
```

**Features:**
- Initialize system with configurable senders/receivers
- Send encrypted messages
- Moderate messages
- Receive and decrypt messages
- Run CloudSim Plus simulation
- View cloudlet execution results
- Monitor system status in real-time

**API Endpoints:**
- `POST /api/init` - Initialize system
- `POST /api/send_message` - Send encrypted message
- `POST /api/moderate` - Moderate messages
- `POST /api/receive` - Receive messages
- `GET /api/status` - Get system status
- `POST /api/run_simulation` - Run CloudSim Plus simulation
- `GET /api/simulation_stats` - Get simulation statistics


### 3. Interactive Workflow

Guided interactive configuration:

```bash
python run.py --interactive
```

Prompts for all configuration options step-by-step.

### 4. Run Demos

Test individual components:

```bash
python run.py --demo phase1          # Certificate Authority
python run.py --demo phase2          # Sender encryption
python run.py --demo phase3          # Receiver decryption
python run.py --demo phase4          # Moderator
python run.py --demo phase5          # Proofs and signatures
python run.py --demo phase6          # Full integration
python run.py --demo cloudsim        # CloudSim Plus demo
```

## ☁️ CloudSim Plus Integration

### Overview

CloudSim Plus transforms every MBAC operation into a cloudlet (task) that executes on virtual machines in a simulated cloud infrastructure. This enables:

- **Performance Evaluation**: Measure execution times and resource utilization
- **Resource Planning**: Understand CPU, RAM, and bandwidth requirements
- **Scalability Analysis**: Test system behavior under different loads
- **Cost Estimation**: Calculate computational costs in MIPS


### Simulation Statistics

```python
stats = workflow.get_simulation_statistics()
# Returns:
# {
#     'total_cloudlets': 10,
#     'completed_cloudlets': 10,
#     'failed_cloudlets': 0,
#     'simulation_time': 45.2,
#     'real_time': 0.15,
#     'total_execution_time': 42.8,
#     'average_execution_time': 4.28
# }
```

### Cloudlet Results

```python
results = workflow.get_cloudlet_results()
# Returns list of dictionaries:
# [
#     {
#         'cloudlet_id': 'cl_0',
#         'task_type': 'encrypt',
#         'status': 'SUCCESS',
#         'vm_id': 'vm_crypto',
#         'execution_time': 5.2,
#         'start_time': 0.1,
#         'finish_time': 5.3,
#         'cpu_cost_mi': 1500,
#         'description': 'Sender Encryption'
#     },
#     ...
# ]
```

## 🖥️ Web UI

### Starting the UI

```bash
python ui/app.py
```

Access at: `http://127.0.0.1:5000`

### UI Features

1. **System Initialization**
   - Configure number of senders and receivers
   - Initialize Certificate Authority
   - Register all entities

2. **Message Operations**
   - Send encrypted messages
   - View message status
   - Monitor message flow

3. **Moderation**
   - Moderate pending messages
   - View moderation decisions
   - Review moderation reports

4. **Message Receiving**
   - Select receiver
   - Decrypt and view messages
   - Verify sender signatures

5. **CloudSim Plus Simulation**
   - Run simulation with configurable max time
   - View cloudlet execution results
   - Monitor simulation statistics
   - See real-time execution metrics

6. **System Status**
   - Real-time system statistics
   - Entity information
   - Message counts
   - Auto-refresh every 5 seconds


### Benchmarks

Run cryptographic performance benchmarks:

```bash
# Run benchmarks
python benchmarks/benchmark.py

# Generate benchmark plots
python benchmarks/plot_results.py
```

**Benchmark Metrics:**
- Key generation times (SKGen, RKGen, JKGen)
- Sender-side encryption performance
- Receiver-side decryption performance
- Moderator-side operation performance
- Storage overhead (keys, ciphertext, reports)

### Architecture Graphs

Generate system architecture visualizations:

```bash
# Main architecture graph
python generate_graph.py

# CloudSim Plus architecture graph
python generate_cloudsim_graph.py
```

## 📁 Project Structure

```
project/
├── run.py                         # Main entry point (START HERE)
├── start.bat                      # Windows startup script
├── start.sh                       # Linux/Mac startup script
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── INSTALL.md                     # Installation guide
│
├── fbme/                          # Core FBME implementation
│   ├── phase1_ca/                 # Certificate Authority
│   ├── phase2_sender/             # Sender with encryption
│   ├── phase3_receiver/           # Receiver with decryption
│   ├── phase4_moderator/          # Moderator/Judge
│   ├── phase5_proofs/             # NIZK proofs and signatures
│   └── phase6_integration/        # Full integration + CloudSim Plus
│       ├── workflow.py            # FBMEWorkflow
│       ├── cloudsim_workflow.py   # FBMECloudSimWorkflow
│       ├── cloudsim_simulation.py # CloudSim Plus engine
│       └── cloud_server.py        # Cloud message storage
│
├── ui/                            # Web UI
│   ├── app.py                     # Flask application
│   ├── templates/                 # HTML templates
│   │   └── index.html             # Main UI page
│   └── static/                    # Static files
│
├── tests/                         # Unit tests
│   └── test_*.py                  # Test files
│
├── demos/                         # Demo scripts
│   └── demo_*.py                  # Demo files
│
├── benchmarks/                    # Performance benchmarks
│   └── benchmark.py               # Benchmark runner
│
├── workflow_demo.py              # Command-line workflow (used by run.py)
├── workflow_interactive.py       # Interactive workflow (used by run.py)
└── generate_*.py                  # Graph generation scripts
```




## 🔧 Troubleshooting

### Common Issues

**Import Errors:**
```bash
# Ensure you're in the project root
cd /path/to/project

# Install in editable mode
pip install -e .
```

**Flask UI Not Starting:**
```bash
# Check if port 5000 is available
# On Windows: netstat -ano | findstr :5000
# On Linux/Mac: lsof -i :5000

# Use a different port
export FLASK_RUN_PORT=5001  # Linux/Mac
set FLASK_RUN_PORT=5001     # Windows
```

**Simulation Not Running:**
- Ensure `enable_simulation=True` when creating workflow
- Check that VMs are properly allocated to hosts
- Verify cloudlets are being created and submitted

**Performance Graphs Not Generating:**
```bash
# Install required packages
pip install matplotlib numpy
```

**Memory Issues:**
- Reduce number of senders/receivers
- Decrease message count
- Use `--no-benchmarks` flag

### Getting Help

- Check the console output for error messages
- Review `workflow_results.json` for detailed results
- Run individual phase demos to isolate issues



## 🎓 Quick Examples

### Start Web UI
```bash
python run.py
# Open http://127.0.0.1:5000 in your browser
```

### Run Workflow
```bash
python run.py --workflow --senders 3 --receivers 5 --messages 2
```

### Run Demo
```bash
python run.py --demo cloudsim
```
## 📊 Performance Analysis

### Performance Graphs

Generate comprehensive performance visualizations:

```bash
python generate_performance_graphs.py
```

**Generated Graphs:**
- `cpu_usage_graph.png` - CPU utilization over time by VM
- `network_delay_graph.png` - Upload vs download delays
- `cost_comparison_graph.png` - VM cost comparison
- `scaling_graph.png` - Multi-user scaling performance






