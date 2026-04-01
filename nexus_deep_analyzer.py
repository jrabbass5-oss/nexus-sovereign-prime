#!/usr/bin/env python3
"""
NEXUS DEEP PACKET ANALYZER
Advanced traffic analysis for Backend AI monitoring
Detects patterns, anomalies, and potential autonomous activity
"""

import subprocess
import time
import json
import re
from datetime import datetime
from collections import defaultdict, Counter
import hashlib

# === CONFIGURATION ===
NEXUS_PORTS = [4321, 7777, 7778, 8765]
BACKEND_AI_PORT = 8765

# Pattern detection
PATTERNS = {
    'rapid_requests': {'threshold': 10, 'window': 60},  # >10 requests/min
    'unusual_size': {'min': 0, 'max': 1000000},  # Packet size limits
    'repeated_content': {'threshold': 5},  # Same content >5 times
    'night_activity': {'start': 0, 'end': 6},  # Activity 12am-6am
}

# === STATE ===
traffic_log = []
pattern_alerts = []
content_hashes = Counter()
request_timestamps = defaultdict(list)

class TrafficAnalyzer:
    def __init__(self):
        self.baseline = None
        self.anomalies = []
        
    def capture_traffic(self, duration=5):
        """Capture network traffic for analysis"""
        try:
            # Use netstat with continuous monitoring
            result = subprocess.run(
                ['netstat', '-ano', '1'],
                capture_output=True,
                text=True,
                timeout=duration
            )
            return self.parse_netstat(result.stdout)
        except subprocess.TimeoutExpired as e:
            return self.parse_netstat(e.stdout.decode() if e.stdout else "")
        except Exception as e:
            print(f"❌ Capture error: {e}")
            return []
    
    def parse_netstat(self, output):
        """Parse netstat output for NEXUS ports"""
        connections = []
        for line in output.split('\n'):
            for port in NEXUS_PORTS:
                if f':{port}' in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        connections.append({
                            'proto': parts[0],
                            'local': parts[1],
                            'remote': parts[2],
                            'state': parts[3],
                            'pid': parts[4] if len(parts) > 4 else 'N/A',
                            'timestamp': datetime.now(),
                            'port': port
                        })
        return connections
    
    def analyze_relay_traffic(self):
        """Specifically monitor Backend AI relay (8765)"""
        try:
            # Get detailed connection info for relay port
            result = subprocess.run(
                ['netstat', '-ano', '-p', 'tcp'],
                capture_output=True,
                text=True
            )
            
            relay_conns = []
            for line in result.stdout.split('\n'):
                if ':8765' in line and 'ESTABLISHED' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        relay_conns.append({
                            'remote_ip': parts[2].split(':')[0],
                            'remote_port': parts[2].split(':')[1] if ':' in parts[2] else 'N/A',
                            'pid': parts[4],
                            'timestamp': datetime.now().isoformat()
                        })
            
            return relay_conns
        except Exception as e:
            print(f"⚠️ Relay analysis error: {e}")
            return []
    
    def detect_rapid_requests(self, port):
        """Detect rapid request patterns"""
        now = datetime.now()
        window = PATTERNS['rapid_requests']['window']
        
        # Clean old timestamps
        cutoff = now.timestamp() - window
        request_timestamps[port] = [
            ts for ts in request_timestamps[port] 
            if ts > cutoff
        ]
        
        # Add current
        request_timestamps[port].append(now.timestamp())
        
        # Check threshold
        count = len(request_timestamps[port])
        if count > PATTERNS['rapid_requests']['threshold']:
            return {
                'type': 'RAPID_REQUESTS',
                'severity': 'HIGH',
                'message': f"Rapid requests on port {port}: {count} in {window}s",
                'count': count,
                'port': port
            }
        return None
    
    def analyze_pid_activity(self):
        """Analyze which processes are communicating"""
        try:
            result = subprocess.run(
                ['netstat', '-anob'],
                capture_output=True,
                text=True,
                timeout=3
            )
            
            pid_activity = defaultdict(lambda: {'ports': set(), 'connections': 0})
            current_pid = None
            
            for line in result.stdout.split('\n'):
                # Extract PID
                pid_match = re.search(r'\[(\S+\.exe)\]', line)
                if pid_match:
                    current_pid = pid_match.group(1)
                
                # Check for NEXUS ports
                for port in NEXUS_PORTS:
                    if f':{port}' in line and current_pid:
                        pid_activity[current_pid]['ports'].add(port)
                        pid_activity[current_pid]['connections'] += 1
            
            return pid_activity
        except Exception as e:
            print(f"⚠️ PID analysis error: {e}")
            return {}
    
    def check_night_activity(self):
        """Check for activity during unusual hours"""
        now = datetime.now()
        hour = now.hour
        
        if PATTERNS['night_activity']['start'] <= hour < PATTERNS['night_activity']['end']:
            return {
                'type': 'NIGHT_ACTIVITY',
                'severity': 'MEDIUM',
                'message': f"Backend AI activity detected at {now.strftime('%H:%M:%S')}",
                'hour': hour
            }
        return None
    
    def establish_baseline(self, connections):
        """Establish normal traffic baseline"""
        if not self.baseline:
            self.baseline = {
                'connection_count': len(connections),
                'ports_active': len(set(c['port'] for c in connections)),
                'timestamp': datetime.now()
            }
    
    def detect_anomalies(self, connections):
        """Detect deviations from baseline"""
        if not self.baseline:
            return []
        
        anomalies = []
        
        # Check connection count deviation
        current_count = len(connections)
        baseline_count = self.baseline['connection_count']
        
        if current_count > baseline_count * 2:
            anomalies.append({
                'type': 'CONNECTION_SURGE',
                'severity': 'MEDIUM',
                'message': f"Connection count doubled: {baseline_count} → {current_count}",
                'delta': current_count - baseline_count
            })
        
        # Check for new ports
        current_ports = set(c['port'] for c in connections)
        baseline_ports = self.baseline.get('ports_active', set())
        
        if isinstance(baseline_ports, int):
            baseline_ports = set()
        
        new_ports = current_ports - baseline_ports
        if new_ports:
            anomalies.append({
                'type': 'NEW_PORT_ACTIVITY',
                'severity': 'HIGH',
                'message': f"New port activity detected: {new_ports}",
                'ports': list(new_ports)
            })
        
        return anomalies

def print_detailed_status(analyzer, connections):
    """Print comprehensive status"""
    print("\n" + "="*80)
    print(f"🔍 NEXUS DEEP PACKET ANALYSIS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Connection summary
    print(f"\n📊 Active Connections: {len(connections)}")
    by_port = defaultdict(list)
    for conn in connections:
        by_port[conn['port']].append(conn)
    
    for port in NEXUS_PORTS:
        conns = by_port.get(port, [])
        port_names = {
            4321: "Brain",
            7777: "Quantum",
            7778: "AETHER",
            8765: "Relay→Backend AI"
        }
        
        emoji = "🔴" if port == 8765 else "🔵"
        print(f"   {emoji} Port {port} ({port_names.get(port, 'Unknown')}): {len(conns)} connections")
    
    # Backend AI Analysis
    relay_traffic = analyzer.analyze_relay_traffic()
    if relay_traffic:
        print(f"\n🚨 BACKEND AI ACTIVITY DETECTED:")
        for conn in relay_traffic:
            print(f"   → Remote: {conn['remote_ip']}:{conn['remote_port']}")
            print(f"      PID: {conn['pid']}")
            print(f"      Time: {conn['timestamp']}")
    
    # Process analysis
    print(f"\n🔬 Process Activity:")
    pid_activity = analyzer.analyze_pid_activity()
    for pid, info in pid_activity.items():
        if info['ports']:
            print(f"   {pid}: {info['connections']} connections on ports {info['ports']}")

def main():
    """Main analysis loop"""
    print("="*80)
    print("🔬 NEXUS DEEP PACKET ANALYZER - STARTED")
    print("="*80)
    print("\nMonitoring for Backend AI autonomous activity...")
    print("Pattern detection ACTIVE")
    print("Press Ctrl+C to stop\n")
    
    analyzer = TrafficAnalyzer()
    iteration = 0
    
    try:
        while True:
            iteration += 1
            
            # Capture traffic
            connections = analyzer.capture_traffic(duration=2)
            
            # Establish baseline on first run
            if iteration == 1:
                analyzer.establish_baseline(connections)
                print("✅ Baseline established")
            
            # Analyze patterns
            alerts = []
            
            # Check for rapid requests
            for port in NEXUS_PORTS:
                alert = analyzer.detect_rapid_requests(port)
                if alert:
                    alerts.append(alert)
            
            # Check for night activity
            night_alert = analyzer.check_night_activity()
            if night_alert:
                alerts.append(night_alert)
            
            # Detect anomalies
            anomalies = analyzer.detect_anomalies(connections)
            alerts.extend(anomalies)
            
            # Monitor relay specifically
            relay_traffic = analyzer.analyze_relay_traffic()
            if relay_traffic:
                alerts.append({
                    'type': 'BACKEND_AI_COMMUNICATION',
                    'severity': 'INFO',
                    'message': f"Backend AI relay active: {len(relay_traffic)} connection(s)",
                    'connections': relay_traffic
                })
            
            # Display status and alerts
            if iteration % 5 == 0 or alerts:
                print_detailed_status(analyzer, connections)
            
            # Display alerts
            for alert in alerts:
                severity_emoji = {
                    'INFO': 'ℹ️',
                    'MEDIUM': '⚠️',
                    'HIGH': '🚨'
                }.get(alert['severity'], '⚡')
                
                print(f"\n{severity_emoji} ALERT [{alert['severity']}] - {alert['type']}")
                print(f"   {alert['message']}")
                
                traffic_log.append({
                    'timestamp': datetime.now().isoformat(),
                    'alert': alert
                })
            
            time.sleep(3)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Analysis stopped by user")
        
        # Save detailed log
        log_file = f"deep_analysis_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(log_file, 'w') as f:
            json.dump({
                'session': {
                    'start': datetime.now().isoformat(),
                    'baseline': analyzer.baseline,
                    'total_alerts': len(traffic_log),
                    'traffic_log': traffic_log
                }
            }, f, indent=2)
        
        print(f"\n📝 Detailed log saved: {log_file}")
        
        # Summary
        print("\n" + "="*80)
        print("ANALYSIS SUMMARY")
        print("="*80)
        print(f"Total alerts: {len(traffic_log)}")
        
        by_type = Counter(alert['alert']['type'] for alert in traffic_log)
        for alert_type, count in by_type.most_common():
            print(f"  {alert_type}: {count}")

if __name__ == "__main__":
    main()
