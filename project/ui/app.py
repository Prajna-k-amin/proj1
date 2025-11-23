"""
Flask web application for FBME UI.
Provides interactive interface for testing FBME system with dynamic data.
"""

import sys
from pathlib import Path
import os

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from flask import Flask, render_template, request, jsonify
from fbme.phase6_integration import FBMEWorkflow, FBMECloudSimWorkflow
from fbme.phase4_moderator import ModerationDecision
import json
import time

# Get absolute path to templates directory
ui_dir = Path(__file__).parent
templates_dir = ui_dir / 'templates'
static_dir = ui_dir / 'static'

# Create static directory if it doesn't exist
static_dir.mkdir(exist_ok=True)

app = Flask(
    __name__,
    template_folder=str(templates_dir),
    static_folder=str(static_dir) if static_dir.exists() else None
)

# Global workflow instance
workflow = None


def init_workflow():
    """Initialize the FBME workflow with CloudSim Plus simulation."""
    global workflow
    if workflow is None:
        workflow = FBMECloudSimWorkflow(enable_simulation=True)
        print(f"[INIT] Created new workflow instance with CloudSim Plus simulation")
    else:
        print(f"[INIT] Using existing workflow instance (plaintexts: {len(workflow.message_plaintexts)})")
    return workflow


@app.route('/')
def index():
    """Main page."""
    try:
        response = app.make_response(render_template('index.html'))
        response.headers['Content-Type'] = 'text/html; charset=utf-8'
        return response
    except Exception as e:
        import traceback
        error_msg = f"Error loading template: {str(e)}\n\n{traceback.format_exc()}"
        return error_msg, 500


@app.route('/api/init', methods=['POST'])
def api_init():
    """Initialize the system with senders, receivers, and moderator."""
    try:
        wf = init_workflow()
        data = request.json or {}
        
        num_senders = int(data.get('num_senders', 2))
        num_receivers = int(data.get('num_receivers', 3))
        
        # Register senders
        sender_ids = []
        for i in range(1, num_senders + 1):
            sender_id = f's{i}'
            wf.register_sender(sender_id)
            sender_ids.append(sender_id)
        
        # Register receivers
        receiver_ids = []
        for i in range(1, num_receivers + 1):
            receiver_id = f'r{i}'
            wf.register_receiver(receiver_id)
            receiver_ids.append(receiver_id)
        
        # Register moderator
        wf.register_moderator('judge')
        
        return jsonify({
            'success': True,
            'senders': sender_ids,
            'receivers': receiver_ids,
            'moderator': 'judge'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/get_keys', methods=['POST'])
def api_get_keys():
    """Get available keys for an entity."""
    try:
        wf = init_workflow()
        data = request.json
        
        entity_id = data.get('entity_id')
        if not entity_id:
            return jsonify({'success': False, 'error': 'Missing entity_id'}), 400
        
        keys = wf.get_available_keys(entity_id)
        
        # Return simplified key info (don't expose private keys)
        keys_info = []
        for key in keys:
            keys_info.append({
                'key_id': key['key_id'],
                'entity_type': key['entity_type'],
                'public_key_preview': key['public_key'][:100] + '...' if len(key['public_key']) > 100 else key['public_key']
            })
        
        return jsonify({
            'success': True,
            'keys': keys_info
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/add_key', methods=['POST'])
def api_add_key():
    """Add a new key pair for an entity."""
    try:
        wf = init_workflow()
        data = request.json
        
        entity_id = data.get('entity_id')
        entity_type = data.get('entity_type', 'sender')  # 'sender' or 'receiver'
        
        if not entity_id:
            return jsonify({'success': False, 'error': 'Missing entity_id'}), 400
        
        key_info = wf.add_key_pair(entity_id, entity_type)
        
        return jsonify({
            'success': True,
            'key_id': key_info['key_id'],
            'public_key_preview': key_info['public_key'][:100] + '...'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/send_message', methods=['POST'])
def api_send_message():
    """Send a message."""
    try:
        wf = init_workflow()
        data = request.json
        
        sender_id = data.get('sender_id')
        receiver_id = data.get('receiver_id')
        message = data.get('message', '')
        sender_key_id = data.get('sender_key_id')  # Optional
        receiver_key_id = data.get('receiver_key_id')  # Optional
        
        if not sender_id or not receiver_id:
            return jsonify({'success': False, 'error': 'Missing sender_id or receiver_id'}), 400
        
        start_time = time.time()
        # Always include proof (franking signature) for MBAC workflow
        message_id = wf.send_message(sender_id, receiver_id, message, 
                                     include_proof=True,
                                     sender_key_id=sender_key_id, 
                                     receiver_key_id=receiver_key_id)
        end_time = time.time()
        
        # Debug: Check if plaintext was stored
        print(f"[DEBUG] Sent message ID: {message_id}")
        print(f"[DEBUG] Plaintext stored: {message_id in wf.message_plaintexts}")
        if message_id in wf.message_plaintexts:
            print(f"[DEBUG] Plaintext preview: {wf.message_plaintexts[message_id][:50]}...")
        
        return jsonify({
            'success': True,
            'message_id': message_id,
            'encryption_time': round((end_time - start_time) * 1000, 2)  # ms
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/moderate', methods=['POST'])
def api_moderate():
    """Moderate pending messages."""
    try:
        wf = init_workflow()
        
        # Debug: Check plaintexts before moderation
        print(f"[DEBUG] Plaintexts available before moderation: {len(wf.message_plaintexts)}")
        print(f"[DEBUG] Plaintext keys: {list(wf.message_plaintexts.keys())[:3]}...")
        
        start_time = time.time()
        reports = wf.moderate_pending_messages()
        end_time = time.time()
        
        reports_data = []
        for report in reports:
            # Mark flagged messages as malicious
            malicious_detected = False
            malicious_reason = ""
            
            # Debug logging
            decision_str = report.decision.value
            reason_str = report.reason[:100] if report.reason else ""
            print(f"[DEBUG] Report - decision: '{decision_str}', reason: '{reason_str}'")
            
            # If decision is FLAGGED, always mark as malicious
            if report.decision == ModerationDecision.FLAGGED:
                malicious_detected = True
                malicious_reason = report.reason
                print(f"[DEBUG] ✓ Message FLAGGED as malicious: {malicious_reason}")
            # Also check reason for keywords (detected patterns, etc.)
            elif any(keyword in report.reason.lower() for keyword in [
                'malicious', 'exceeds', 'detected', 'pattern', 'injection', 'xss', 'sql', 'command'
            ]):
                malicious_detected = True
                malicious_reason = report.reason
                print(f"[DEBUG] ✓ Message detected as malicious via keywords: {malicious_reason}")
            else:
                print(f"[DEBUG] ✗ Message NOT marked as malicious (decision: {decision_str})")
            
            reports_data.append({
                'message_id': report.message_id[:16] + '...',
                'sender_id': report.sender_id,
                'receiver_id': report.receiver_id,
                'decision': decision_str,
                'reason': report.reason,
                'timestamp': report.timestamp.isoformat(),
                'malicious_detected': malicious_detected,
                'malicious_reason': malicious_reason
            })
        
        malicious_count = sum(1 for r in reports_data if r['malicious_detected'])
        print(f"[DEBUG] Summary: {len(reports_data)} reports, {malicious_count} marked as malicious")
        
        return jsonify({
            'success': True,
            'reports': reports_data,
            'moderation_time': round((end_time - start_time) * 1000, 2)  # ms
        })
    except Exception as e:
        import traceback
        print(f"[ERROR] Moderation error: {e}")
        print(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/receive', methods=['POST'])
def api_receive():
    """Receive messages for a receiver."""
    try:
        wf = init_workflow()
        data = request.json
        
        receiver_id = data.get('receiver_id')
        receiver_key_id = data.get('receiver_key_id')  # Optional
        
        if not receiver_id:
            return jsonify({'success': False, 'error': 'Missing receiver_id'}), 400
        
        start_time = time.time()
        messages = wf.receive_messages(receiver_id, receiver_key_id=receiver_key_id)
        end_time = time.time()
        
        messages_data = []
        for msg in messages:
            franking_sig = None
            if hasattr(msg, 'franking_signature') and msg.franking_signature:
                try:
                    if hasattr(msg.franking_signature, 'to_dict'):
                        franking_sig = msg.franking_signature.to_dict()
                    else:
                        franking_sig = {'present': True}  # Indicate presence without full details
                except Exception:
                    franking_sig = {'present': True}
            
            messages_data.append({
                'sender_id': msg.sender_id,
                'receiver_id': msg.receiver_id,
                'plaintext': msg.plaintext,
                'decryption_successful': msg.decryption_successful,
                'signature_valid': msg.signature_valid,
                'franking_signature': franking_sig
            })
        
        return jsonify({
            'success': True,
            'messages': messages_data,
            'decryption_time': round((end_time - start_time) * 1000, 2)  # ms
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/report_malicious', methods=['POST'])
def api_report_malicious():
    """Report malicious content (MBAC Report() function)."""
    try:
        wf = init_workflow()
        data = request.json
        
        receiver_id = data.get('receiver_id')
        message_index = data.get('message_index')  # Index of message in received messages
        message_id = data.get('message_id')  # Optional direct message ID
        report_reason = data.get('report_reason', '')  # Optional user-provided reason
        message_data = data.get('message_data')  # Optional: message data from frontend cache
        
        if not receiver_id:
            return jsonify({'success': False, 'error': 'Missing receiver_id'}), 400
        
        # If message data is provided from frontend, use it directly
        if message_data:
            from fbme.phase3_receiver import DecryptedMessage
            from fbme.phase2_sender import FrankingSignature
            
            # Reconstruct DecryptedMessage from frontend data
            franking_sig = None
            if message_data.get('franking_signature'):
                try:
                    franking_sig = FrankingSignature.from_dict(message_data['franking_signature'])
                except:
                    pass
            
            decrypted_message = DecryptedMessage(
                plaintext=message_data.get('plaintext', ''),
                sender_id=message_data.get('sender_id', ''),
                receiver_id=message_data.get('receiver_id', receiver_id),
                signature_valid=message_data.get('signature_valid', False),
                decryption_successful=message_data.get('decryption_successful', True),
                franking_signature=franking_sig
            )
        else:
            # Try to get messages from workflow (may be empty if already delivered)
            messages = wf.receive_messages(receiver_id)
            
            if not messages:
                # If no messages from receive_messages, try to get from stored messages
                # This handles the case where messages were already delivered
                return jsonify({
                    'success': False, 
                    'error': 'No messages available for reporting. Messages may have been already delivered. Please provide message data from the frontend.'
                }), 400
            
            # Select message by index or message_id
            decrypted_message = None
            if message_index is not None and 0 <= message_index < len(messages):
                decrypted_message = messages[message_index]
            elif message_id:
                for msg in messages:
                    # Try to match message (simplified - in practice would use actual message_id)
                    if hasattr(msg, 'message_id') and msg.message_id == message_id:
                        decrypted_message = msg
                        break
            else:
                # Default to first message
                decrypted_message = messages[0]
            
            if not decrypted_message:
                return jsonify({'success': False, 'error': 'Message not found'}), 400
        
        # Report malicious content
        report = wf.report_malicious_content(receiver_id, message_id=message_id, decrypted_message=decrypted_message)
        
        # Add user-provided reason if given
        if report_reason:
            report['user_reason'] = report_reason
        
        return jsonify({
            'success': True,
            'report': report
        })
    except Exception as e:
        import traceback
        print(f"[ERROR] Report malicious error: {e}\n{traceback.format_exc()}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/judge_report', methods=['POST'])
def api_judge_report():
    """Judge a report (MBAC Judge() function)."""
    try:
        wf = init_workflow()
        data = request.json
        
        report = data.get('report')
        if not report:
            return jsonify({'success': False, 'error': 'Missing report data'}), 400
        
        # Judge the report
        is_accountable, reason = wf.judge_report(report)
        
        return jsonify({
            'success': True,
            'is_accountable': is_accountable,
            'reason': reason
        })
    except Exception as e:
        import traceback
        print(f"[ERROR] Judge report error: {e}\n{traceback.format_exc()}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/status', methods=['GET'])
def api_status():
    """Get system status."""
    try:
        wf = init_workflow()
        status = wf.get_system_status()
        
        # Add simulation statistics if available
        if hasattr(wf, 'get_simulation_statistics'):
            sim_stats = wf.get_simulation_statistics()
            if sim_stats:
                status['simulation'] = sim_stats
        
        return jsonify({
            'success': True,
            'status': status
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/simulation_stats', methods=['GET'])
def api_simulation_stats():
    """Get CloudSim Plus simulation statistics."""
    try:
        wf = init_workflow()
        
        if not hasattr(wf, 'get_simulation_statistics'):
            return jsonify({
                'success': False,
                'error': 'Simulation not enabled'
            }), 400
        
        stats = wf.get_simulation_statistics()
        cloudlet_results = wf.get_cloudlet_results() if hasattr(wf, 'get_cloudlet_results') else []
        
        return jsonify({
            'success': True,
            'statistics': stats,
            'cloudlet_results': cloudlet_results
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/run_simulation', methods=['POST'])
def api_run_simulation():
    """Run CloudSim Plus simulation."""
    try:
        wf = init_workflow()
        
        if not hasattr(wf, 'run_simulation'):
            return jsonify({
                'success': False,
                'error': 'Simulation not enabled'
            }), 400
        
        data = request.json or {}
        max_time = float(data.get('max_time', 100.0))
        
        # Track cloudlets before running
        cloudlets_before = len(wf.get_cloudlet_results())
        
        # Check pending and running cloudlets
        pending_count = 0
        running_count = 0
        total_cloudlets = 0
        if hasattr(wf, 'simulation') and wf.simulation:
            pending_count = len(wf.simulation.cloudlet_queue)
            running_count = len(wf.simulation.running_cloudlets)
            total_cloudlets = wf.simulation.stats.get('total_cloudlets', 0)
        
        print(f"\n[Simulation] Starting simulation...")
        print(f"  - Existing completed cloudlets: {cloudlets_before}")
        print(f"  - Pending cloudlets in queue: {pending_count}")
        print(f"  - Currently running cloudlets: {running_count}")
        print(f"  - Total cloudlets created: {total_cloudlets}")
        
        # Run simulation
        stats = wf.run_simulation(max_time=max_time, reset_completed=False)
        
        cloudlets_after = len(wf.get_cloudlet_results())
        new_cloudlets = cloudlets_after - cloudlets_before
        
        print(f"[Simulation] Completed!")
        print(f"  - Total completed cloudlets: {cloudlets_after}")
        print(f"  - Newly completed in this run: {new_cloudlets}")
        print(f"  - Simulation time: {stats.get('simulation_time', 0):.2f}s")
        
        # Print cloudlet execution results table (show only newly completed)
        if new_cloudlets > 0:
            print_cloudlet_results_table(wf, only_recent=True)
        else:
            print("\n-------- Cloudlet Execution Results --------")
            if pending_count > 0 or running_count > 0:
                print(f"No new cloudlets completed, but {pending_count} pending and {running_count} running.")
                print("Try increasing max simulation time or wait for cloudlets to complete.")
            else:
                print("No new cloudlets to process.")
                print("Send messages, moderate, or receive messages first to create cloudlets.")
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def print_cloudlet_results_table(workflow, only_recent: bool = False):
    """Print cloudlet execution results table to console."""
    if not hasattr(workflow, 'get_cloudlet_results'):
        return
    
    cloudlets = workflow.get_cloudlet_results(only_recent=only_recent)
    
    if not cloudlets:
        print("\n-------- Cloudlet Execution Results --------")
        print("No cloudlets completed yet.")
        return
    
    # Map task types to descriptions
    task_descriptions = {
        'encrypt': 'Sender Encryption',
        'decrypt': 'Receiver Decryption',
        'moderate': 'Moderator Judge',
        'store': 'Upload to Cloud',
        'forward': 'Download from Cloud'
    }
    
    # Print table header
    print("\n" + "-------- Cloudlet Execution Results --------")
    print(f"{'Cloudlet ID':<12} | {'Status':<10} | {'VM':<15} | {'Time':<6} | {'Start':<6} | {'Finish':<7} | {'CPU (MI)':<20}")
    print("-" * 95)
    
    # Print each cloudlet
    for idx, cl in enumerate(cloudlets):
        cloudlet_id = idx
        status = 'SUCCESS' if cl.get('status') in ['COMPLETED', 'SUCCESS'] else cl.get('status', 'UNKNOWN')
        # Use actual VM ID instead of numeric mapping
        vm_id = cl.get('vm_id', 'N/A') if cl.get('vm_id') else 'N/A'
        vm_id_display = vm_id  # Show full VM ID
        time_val = f"{cl.get('execution_time', 0):.1f}" if cl.get('execution_time') else 'N/A'
        start = f"{cl.get('start_time', 0):.1f}" if cl.get('start_time') is not None else 'N/A'
        finish = f"{cl.get('finish_time', 0):.1f}" if cl.get('finish_time') is not None else 'N/A'
        cpu_mi = cl.get('length', 'N/A')
        
        # Get task description
        task_type = cl.get('task_type', '').lower()
        task_desc = task_descriptions.get(task_type, '')
        
        # Format CPU (MI) with description on same line
        if cpu_mi != 'N/A' and task_desc:
            cpu_str = f"{cpu_mi:<10} ({task_desc})"
        elif cpu_mi != 'N/A':
            cpu_str = f"{cpu_mi:<10}"
        else:
            cpu_str = 'N/A'
        
        print(f"{cloudlet_id:<12} | {status:<10} | {vm_id_display:<15} | {time_val:<6} | {start:<6} | {finish:<7} | {cpu_str}")
    
    print("-" * 95)
    print()


@app.route('/api/benchmark', methods=['POST'])
def api_benchmark():
    """Run dynamic benchmark test."""
    try:
        from benchmarks.benchmark import FBMEBenchmark
        
        data = request.json or {}
        num_receivers = int(data.get('num_receivers', 10))
        iterations = int(data.get('iterations', 3))
        test_type = data.get('test_type', 'all')  # 'all', 'key_gen', 'sender', 'receiver', 'moderator'
        
        benchmark = FBMEBenchmark()
        results = {}
        
        if test_type in ['all', 'key_gen']:
            results['key_generation'] = benchmark.benchmark_key_generation(iterations=iterations)
        
        if test_type in ['all', 'sender']:
            times = []
            for _ in range(iterations):
                time_taken = benchmark.benchmark_sender_side(num_receivers)
                times.append(time_taken)
            import statistics
            results['sender_side'] = {
                'num_receivers': num_receivers,
                'avg_time_seconds': round(statistics.mean(times), 4),
                'avg_time_ms': round(statistics.mean(times) * 1000, 2)
            }
        
        if test_type in ['all', 'receiver']:
            times = []
            for _ in range(iterations):
                time_taken = benchmark.benchmark_receiver_side(num_receivers)
                times.append(time_taken)
            import statistics
            results['receiver_side'] = {
                'num_messages': num_receivers,
                'avg_time_seconds': round(statistics.mean(times), 4),
                'avg_time_ms': round(statistics.mean(times) * 1000, 2)
            }
        
        if test_type in ['all', 'moderator']:
            times = []
            for _ in range(iterations):
                time_taken = benchmark.benchmark_moderator_side(num_receivers)
                times.append(time_taken)
            import statistics
            results['moderator_side'] = {
                'num_messages': num_receivers,
                'avg_time_seconds': round(statistics.mean(times), 4),
                'avg_time_ms': round(statistics.mean(times) * 1000, 2)
            }
        
        return jsonify({
            'success': True,
            'results': results,
            'parameters': {
                'num_receivers': num_receivers,
                'iterations': iterations,
                'test_type': test_type
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("FBME Web UI")
    print("=" * 60)
    print()
    print(f"Template folder: {app.template_folder}")
    print(f"Static folder: {app.static_folder}")
    print()
    print("Starting server on http://127.0.0.1:5000")
    print("Open your browser and navigate to the URL above")
    print()
    print("Press Ctrl+C to stop the server")
    print()
    try:
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    except Exception as e:
        print(f"Error starting server: {e}")
        import traceback
        traceback.print_exc()
