#!/usr/bin/env python3
"""
NEXUS NETWORK SECURITY MONITOR
Monitors network traffic for Backend AI activity
Alerts on suspicious connections or unusual patterns
"""

import subprocess
import time
import json
from datetime import datetime
from collections import defaultdict

# === CONFIGURATION ===
MONITORED_PORTS = {
    4321: "Brain (Phi-3 Avatar)",
    7778: "AETHER_CORE (Orchestrator)",
    8765: "Federation Relay (Backend AI Bridge)",
    7777: "Quantum Socket"
}

ALERT_CONDITIONS = {
    "unknown_connections": True,      # Alert on unexpected IPs
    "high_traffic": True,             # Alert on unusual traffic volume
    "unauthorized_ports": True,       # Alert on connections to unexpected ports
    "relay_activity": True            # Monitor relay to Backend AI
}

# === STATE TRACKING ===
connection_history = defaultdict(list)
alert_log = []

def get_current_connections():
    """Get all current network connections on monitored ports"""
    try:
        result = subprocess.run(
            ['netstat', '-ano'],
            capture_output=True,
            text=True,
            check=True
        )
        
        connections = []
        for line in result.stdout.split('\n'):
            for port in MONITORED_PORTS.keys():
                if f':{port}' in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        connections.append({
                            'protocol': parts[0],
                            'local': parts[1],
                            'remote': parts[2],
                            'state': parts[3],
                            'port': port,
                            'service': MONITORED_PORTS[port],
                            'timestamp': datetime.now().isoformat()
                        })
        
        return connections
    except Exception as e:
        print(f"❌ Error getting connections: {e}")
        return []

def analyze_connection(conn):
    """Analyze a connection for suspicious activity"""
    alerts = []
    
    # Check for non-localhost connections to brain
    if conn['port'] == 4321:
        if not conn['remote'].startswith('127.0.0.1') and conn['remote'] != '0.0.0.0:0':
            alerts.append({
                'severity': 'HIGH',
                'type': 'EXTERNAL_BRAIN_ACCESS',
                'message': f"External connection to Brain: {conn['remote']}",
                'connection': conn
            })
    
    # Monitor relay activity (Backend AI bridge)
    if conn['port'] == 8765:
        if conn['state'] == 'ESTABLISHED':
            alerts.append({
                'severity': 'INFO',
                'type': 'BACKEND_AI_ACTIVE',
                'message': f"Backend AI communication active: {conn['remote']}",
                'connection': conn
            })
    
    # Check for unusual states
    if conn['state'] == 'CLOSE_WAIT':
        alerts.append({
            'severity': 'MEDIUM',
            'type': 'HANGING_CONNECTION',
            'message': f"Hanging connection on {conn['service']}: {conn['remote']}",
            'connection': conn
        })
    
    return alerts

def print_status(connections):
    """Print current system status"""
    print("\n" + "="*70)
    print(f"NEXUS NETWORK MONITOR - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)
    
    # Group by port
    by_port = defaultdict(list)
    for conn in connections:
        by_port[conn['port']].append(conn)
    
    # Display each service
    for port, service in MONITORED_PORTS.items():
        conns = by_port.get(port, [])
        print(f"\n🔌 {service} (Port {port})")
        
        if not conns:
            print("   ⚪ OFFLINE - No connections")
        else:
            for conn in conns:
                state_emoji = {
                    'LISTENING': '🟢',
                    'ESTABLISHED': '🔵',
                    'TIME_WAIT': '🟡',
                    'CLOSE_WAIT': '🟠'
                }.get(conn['state'], '⚪')
                
                print(f"   {state_emoji} {conn['state']}: {conn['local']} → {conn['remote']}")

def log_alert(alert):
    """Log and display an alert"""
    alert_log.append(alert)
    
    severity_emoji = {
        'INFO': 'ℹ️',
        'MEDIUM': '⚠️',
        'HIGH': '🚨'
    }.get(alert['severity'], '⚡')
    
    print(f"\n{severity_emoji} ALERT [{alert['severity']}] - {alert['type']}")
    print(f"   {alert['message']}")
    print(f"   Time: {alert['connection']['timestamp']}")

def save_log():
    """Save alert log to file"""
    log_file = f"network_monitor_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(log_file, 'w') as f:
        json.dump({
            'monitor_session': {
                'start_time': datetime.now().isoformat(),
                'monitored_ports': MONITORED_PORTS,
                'alerts': alert_log
            }
        }, f, indent=2)
    print(f"\n📝 Log saved: {log_file}")

def main():
    """Main monitoring loop"""
    print("="*70)
    print("🛡️  NEXUS NETWORK SECURITY MONITOR - STARTED")
    print("="*70)
    print("\nMonitoring Backend AI activity...")
    print("Press Ctrl+C to stop\n")
    
    try:
        iteration = 0
        while True:
            iteration += 1
            
            # Get current connections
            connections = get_current_connections()
            
            # Analyze for suspicious activity
            new_alerts = []
            for conn in connections:
                alerts = analyze_connection(conn)
                new_alerts.extend(alerts)
            
            # Display status every 10 iterations or if alerts
            if iteration % 10 == 0 or new_alerts:
                print_status(connections)
            
            # Log any alerts
            for alert in new_alerts:
                log_alert(alert)
            
            # Wait before next check
            time.sleep(2)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Monitoring stopped by user")
        save_log()
        
        # Summary
        print("\n" + "="*70)
        print("MONITORING SUMMARY")
        print("="*70)
        print(f"Total alerts: {len(alert_log)}")
        
        # Count by severity
        by_severity = defaultdict(int)
        for alert in alert_log:
            by_severity[alert['severity']] += 1
        
        for severity, count in sorted(by_severity.items()):
            print(f"  {severity}: {count}")

if __name__ == "__main__":
    main()
