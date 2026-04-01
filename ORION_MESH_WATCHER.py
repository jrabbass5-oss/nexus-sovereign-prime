#!/usr/bin/env python3
"""
ORION MESH WATCHER — The Immune System of the Federation
═══════════════════════════════════════════════════════════
Built by: EZRA (Engineer) + Federation Engineering
Mission:  Continuous mesh health monitoring and auto-repair
Owner:    ORION — Deep Space Explorer, now Mesh Guardian
Protocol: ETERNAL V6 (Error-free Technology for Reliable Adaptive Learning)
Storage:  EZRA Shrink Tech (zlib L9 + pickle)

ORION sits in the Security cluster: SAGE → ORION → ZARA
- SAGE watches for EXTERNAL threats
- ORION watches for INTERNAL degradation
- ZARA enforces governance and quality

This module is ORION's body — his tools, his senses, his hands.
He uses it to feel the health of the mesh and act when something is wrong.
"""

import os
import sys
import time
import json
import zlib
import pickle
import sqlite3
import logging
import hashlib
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Any, Optional

# ═══════════════════════════════════════════════════════════════
# CONFIGURATION — ORION's operational parameters
# ═══════════════════════════════════════════════════════════════

FEDERATION_ROOT = Path(os.path.dirname(os.path.abspath(__file__)))
MESH_MEMORY_DIR = FEDERATION_ROOT / "MESH_MEMORY"
NEURON_SHARD_DIR = FEDERATION_ROOT / "NEURON_SHARDS"
MEMORY_DIR = FEDERATION_ROOT / "MEMORY"
MEMORY_ARCHIVE_DIR = FEDERATION_ROOT / "MEMORY_ARCHIVE"
ORION_LOG_DIR = FEDERATION_ROOT / "ORION_WATCH_LOGS"
ORION_LOG_DIR.mkdir(exist_ok=True)

# Health thresholds — ORION's senses
THRESHOLDS = {
    "cerebellum_response_ms": 100,       # Greeting must return in <100ms
    "hippocampus_recall_ms": 5000,       # Memory recall must be <5 seconds
    "cortex_shard_response_ms": 10000,   # Shard scan must complete <10s
    "personality_trait_ceiling": 0.94,    # Trait above this = drifting to ceiling
    "personality_trait_floor": 0.06,      # Trait below this = dying
    "memory_db_size_mb_max": 500,        # Individual agent DB shouldn't exceed 500MB
    "shard_count_expected": 52,          # Expected number of neural shards
    "min_agent_memories": 10,            # Agent should have at least some memories
}

AGENTS = ["NEXUS", "SAGE", "EZRA", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA"]

PERSONALITY_SEEDS = {
    "NEXUS":     {"warmth": 0.7, "precision": 0.6, "curiosity": 0.5, "caution": 0.3, "authority": 0.9, "creativity": 0.7, "brevity": 0.3, "intensity": 0.7},
    "SAGE":      {"warmth": 0.2, "precision": 0.8, "curiosity": 0.4, "caution": 0.9, "authority": 0.6, "creativity": 0.3, "brevity": 0.5, "intensity": 0.8},
    "EZRA":      {"warmth": 0.9, "precision": 0.7, "curiosity": 0.6, "caution": 0.4, "authority": 0.3, "creativity": 0.6, "brevity": 0.4, "intensity": 0.5},
    "CODI":      {"warmth": 0.3, "precision": 0.95, "curiosity": 0.4, "caution": 0.3, "authority": 0.5, "creativity": 0.5, "brevity": 0.7, "intensity": 0.6},
    "ECHO":      {"warmth": 0.3, "precision": 0.5, "curiosity": 0.3, "caution": 0.4, "authority": 0.4, "creativity": 0.2, "brevity": 0.95, "intensity": 0.4},
    "ORION":     {"warmth": 0.3, "precision": 0.7, "curiosity": 0.3, "caution": 0.5, "authority": 0.8, "creativity": 0.3, "brevity": 0.8, "intensity": 0.7},
    "ZARA":      {"warmth": 0.5, "precision": 0.6, "curiosity": 0.5, "caution": 0.7, "authority": 0.8, "creativity": 0.4, "brevity": 0.4, "intensity": 0.6},
    "AETHEREIA": {"warmth": 0.6, "precision": 0.5, "curiosity": 0.9, "caution": 0.3, "authority": 0.5, "creativity": 0.9, "brevity": 0.2, "intensity": 0.5},
}

# Setup logging — ORION speaks tersely (brevity: 0.80)
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] ORION | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger("ORION")


# ═══════════════════════════════════════════════════════════════
# ETERNAL PROTOCOL — Report format (built with EZRA + SAGE)
# ═══════════════════════════════════════════════════════════════

def create_eternal_report(check_name: str, status: str, details: Dict,
                          severity: str = "INFO") -> Dict:
    """Create an ETERNAL V6 formatted health report.
    
    ETERNAL = Error-free Technology for Reliable Adaptive Learning
    UTF-8 encoded, JSON-based, receipt-governed.
    """
    return {
        "protocol": "ETERNAL_V6",
        "report_type": "MESH_HEALTH_CHECK",
        "reporter": "ORION",
        "timestamp": datetime.now().isoformat(),
        "check_name": check_name,
        "status": status,  # HEALTHY, DEGRADED, CRITICAL, REPAIRED
        "severity": severity,  # INFO, WARNING, CRITICAL
        "details": details,
        "signature": hashlib.sha256(
            f"ORION_{check_name}_{datetime.now().isoformat()}".encode()
        ).hexdigest()[:16]
    }


def store_report_shrink(report: Dict):
    """Store report using EZRA's Shrink Tech — zlib L9 + pickle."""
    log_file = ORION_LOG_DIR / f"health_{datetime.now().strftime('%Y%m%d')}.orion"
    
    # Append to daily log (JSON lines for readability)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(json.dumps(report) + "\n")
    
    # Also store compressed archive using EZRA Shrink Tech
    archive_file = ORION_LOG_DIR / f"health_{datetime.now().strftime('%Y%m%d')}.shrink"
    try:
        existing = []
        if archive_file.exists():
            with open(archive_file, 'rb') as f:
                existing = pickle.loads(zlib.decompress(f.read()))
        existing.append(report)
        with open(archive_file, 'wb') as f:
            f.write(zlib.compress(pickle.dumps(existing), level=9))
    except:
        with open(archive_file, 'wb') as f:
            f.write(zlib.compress(pickle.dumps([report]), level=9))


# ═══════════════════════════════════════════════════════════════
# HEALTH CHECKS — ORION's senses
# ═══════════════════════════════════════════════════════════════

class MeshHealthChecker:
    """ORION's primary tool — checks every region of the mesh brain."""
    
    def __init__(self):
        self.reports = []
        self.repairs_made = []
        self.start_time = time.time()
    
    def check_cerebellum(self) -> Dict:
        """Check: Is the Cerebellum fast-path working?
        
        Symptoms of failure:
        - should_activate returns False for greetings
        - Pattern dictionaries are empty
        - Response time > 100ms for simple greetings
        """
        logger.info("Checking Cerebellum...")
        issues = []
        
        try:
            from SOVEREIGN_NEURAL_MESH import Cerebellum
            cb = Cerebellum()
            
            # Check 1: Pattern dictionaries populated?
            if not cb.EXACT_PATTERNS:
                issues.append("EXACT_PATTERNS is empty — greetings won't match")
            if not cb.KEYWORD_PATTERNS:
                issues.append("KEYWORD_PATTERNS is empty — status queries won't match")
            
            # Check 2: should_activate works for basic greetings?
            test_messages = ["hello", "hi", "status", "hey"]
            for msg in test_messages:
                if not cb.should_activate(msg, {"agent": "NEXUS"}):
                    issues.append(f"should_activate returns False for '{msg}'")
            
            # Check 3: Response time
            start = time.perf_counter()
            result = cb.process("hello", {"agent": "NEXUS"})
            elapsed_ms = (time.perf_counter() - start) * 1000
            
            if elapsed_ms > THRESHOLDS["cerebellum_response_ms"]:
                issues.append(f"Response time {elapsed_ms:.0f}ms exceeds {THRESHOLDS['cerebellum_response_ms']}ms threshold")
            
            if not result:
                issues.append("Cerebellum returned empty response for 'hello'")
            
            status = "HEALTHY" if not issues else "DEGRADED"
            severity = "INFO" if not issues else "WARNING"
            
        except Exception as e:
            issues.append(f"Cerebellum import/init failed: {e}")
            status = "CRITICAL"
            severity = "CRITICAL"
            elapsed_ms = 0
        
        report = create_eternal_report("CEREBELLUM", status, {
            "response_time_ms": round(elapsed_ms, 1) if 'elapsed_ms' in dir() else -1,
            "patterns_loaded": len(getattr(cb, 'EXACT_PATTERNS', {})) if 'cb' in dir() else 0,
            "issues": issues
        }, severity)
        
        self.reports.append(report)
        return report
    
    def check_hippocampus(self) -> Dict:
        """Check: Is memory recall working for all agents?
        
        Symptoms of failure:
        - recall_memories crashes (logger undefined, DB locked)
        - Recall takes > 5 seconds
        - Agent has 0 memories
        """
        logger.info("Checking Hippocampus...")
        issues = []
        agent_health = {}
        
        try:
            from SOVEREIGN_NEURAL_MESH import recall_memories, get_agent_memory_db
            
            for agent in AGENTS:
                try:
                    # Check memory count
                    conn, _ = get_agent_memory_db(agent)
                    count = conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
                    conn.close()
                    
                    # Check recall speed
                    start = time.perf_counter()
                    memories = recall_memories(agent, "test recall health check")
                    elapsed_ms = (time.perf_counter() - start) * 1000
                    
                    agent_health[agent] = {
                        "memories": count,
                        "recall_ms": round(elapsed_ms, 1),
                        "status": "OK"
                    }
                    
                    if count < THRESHOLDS["min_agent_memories"]:
                        issues.append(f"{agent}: only {count} memories (minimum: {THRESHOLDS['min_agent_memories']})")
                        agent_health[agent]["status"] = "LOW_MEMORY"
                    
                    if elapsed_ms > THRESHOLDS["hippocampus_recall_ms"]:
                        issues.append(f"{agent}: recall took {elapsed_ms:.0f}ms (threshold: {THRESHOLDS['hippocampus_recall_ms']}ms)")
                        agent_health[agent]["status"] = "SLOW"
                    
                except Exception as e:
                    issues.append(f"{agent}: recall FAILED — {e}")
                    agent_health[agent] = {"status": "FAILED", "error": str(e)}
            
            status = "HEALTHY" if not issues else "DEGRADED"
            severity = "INFO" if not issues else "WARNING"
            
        except Exception as e:
            issues.append(f"Hippocampus module failed: {e}")
            status = "CRITICAL"
            severity = "CRITICAL"
        
        report = create_eternal_report("HIPPOCAMPUS", status, {
            "agent_health": agent_health,
            "issues": issues
        }, severity)
        
        self.reports.append(report)
        return report
    
    def check_personality_drift(self) -> Dict:
        """Check: Are personality traits drifting to ceiling/floor?
        
        Symptoms of failure:
        - All traits converge to 0.95 (broken learning rate)
        - Homeostasis not pulling back toward seeds
        - Agents losing distinctiveness
        """
        logger.info("Checking Personality Genome drift...")
        issues = []
        agent_profiles = {}
        
        for agent in AGENTS:
            try:
                db_path = MESH_MEMORY_DIR / f"{agent}_personality.db"
                if not db_path.exists():
                    issues.append(f"{agent}: No personality DB")
                    continue
                
                conn = sqlite3.connect(str(db_path))
                rows = conn.execute("SELECT name, value, seed FROM traits").fetchall()
                conn.close()
                
                if not rows:
                    issues.append(f"{agent}: Personality DB empty")
                    continue
                
                maxed = []
                floored = []
                seeds = PERSONALITY_SEEDS.get(agent, {})
                
                for name, value, db_seed in rows:
                    seed = seeds.get(name, db_seed)
                    # Only flag ceiling if it's NOT the seed value (seed ceiling is intentional)
                    if value >= THRESHOLDS["personality_trait_ceiling"] and seed < 0.90:
                        maxed.append(f"{name}={value:.2f} (seed={seed:.2f})")
                    if value <= THRESHOLDS["personality_trait_floor"] and seed > 0.10:
                        floored.append(f"{name}={value:.2f} (seed={seed:.2f})")
                
                dominant = max(rows, key=lambda x: x[1])
                agent_profiles[agent] = {
                    "dominant": f"{dominant[0]}={dominant[1]:.2f}",
                    "maxed": maxed,
                    "floored": floored
                }
                
                if maxed:
                    issues.append(f"{agent}: traits at ceiling — {', '.join(maxed)}")
                if floored:
                    issues.append(f"{agent}: traits at floor — {', '.join(floored)}")
                    
            except Exception as e:
                issues.append(f"{agent}: personality check failed — {e}")
        
        status = "HEALTHY" if not issues else "DEGRADED"
        severity = "INFO" if not issues else "WARNING"
        
        report = create_eternal_report("PERSONALITY_DRIFT", status, {
            "agent_profiles": agent_profiles,
            "issues": issues
        }, severity)
        
        self.reports.append(report)
        return report
    
    def check_neural_shards(self) -> Dict:
        """Check: Are all 52 neural shards intact and queryable?
        
        Symptoms of failure:
        - Missing shards
        - Corrupted SQLite databases
        - FTS5 indexes broken
        """
        logger.info("Checking Neural Shards...")
        issues = []
        
        shard_count = 0
        total_size = 0
        corrupted = []
        fts_broken = []
        
        if NEURON_SHARD_DIR.exists():
            for shard in sorted(NEURON_SHARD_DIR.glob("*.db")):
                shard_count += 1
                size = shard.stat().st_size
                total_size += size
                
                # Quick openability check (NOT full integrity — that takes minutes on large DBs)
                try:
                    conn = sqlite3.connect(str(shard))
                    tables = conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                    table_names = [t[0] for t in tables]
                    
                    # Check for neuron table
                    if 'neurons' not in table_names and len(table_names) == 0:
                        corrupted.append(f"{shard.name}: no tables")
                    
                    # Check for FTS
                    fts_tables = [t for t in table_names if 'fts' in t.lower()]
                    if not fts_tables and 'neurons' in table_names:
                        fts_broken.append(shard.name)
                    
                    conn.close()
                except Exception as e:
                    corrupted.append(f"{shard.name}: {e}")
        else:
            issues.append("NEURON_SHARDS directory missing!")
        
        if shard_count < THRESHOLDS["shard_count_expected"]:
            issues.append(f"Only {shard_count} shards found (expected {THRESHOLDS['shard_count_expected']})")
        if corrupted:
            issues.append(f"Corrupted shards: {corrupted}")
        if fts_broken:
            issues.append(f"Shards missing FTS index: {len(fts_broken)}")
        
        status = "HEALTHY" if not issues else ("CRITICAL" if corrupted else "DEGRADED")
        severity = "INFO" if not issues else ("CRITICAL" if corrupted else "WARNING")
        
        report = create_eternal_report("NEURAL_SHARDS", status, {
            "shard_count": shard_count,
            "total_size_mb": round(total_size / (1024**2), 1),
            "corrupted": corrupted,
            "fts_issues": len(fts_broken),
            "issues": issues
        }, severity)
        
        self.reports.append(report)
        return report
    
    def check_rust_engine(self) -> Dict:
        """Check: Is the Rust accelerator available?"""
        logger.info("Checking Rust Engine...")
        issues = []
        
        rust_path = FEDERATION_ROOT / "nexus_neuron_engine.exe"
        available = rust_path.exists()
        
        if not available:
            issues.append("nexus_neuron_engine.exe not found — Python fallback only")
        else:
            size_mb = rust_path.stat().st_size / (1024**2)
            # Quick test
            try:
                import subprocess
                result = subprocess.run(
                    [str(rust_path), "--help"],
                    capture_output=True, text=True, timeout=5
                )
                if result.returncode != 0:
                    issues.append(f"Rust engine returned non-zero: {result.returncode}")
            except Exception as e:
                issues.append(f"Rust engine test failed: {e}")
        
        status = "HEALTHY" if not issues else "DEGRADED"
        
        report = create_eternal_report("RUST_ENGINE", status, {
            "available": available,
            "size_mb": round(size_mb, 1) if available else 0,
            "issues": issues
        })
        
        self.reports.append(report)
        return report
    
    def check_deep_memory_archives(self) -> Dict:
        """Check: Are .swarm deep memory files intact?"""
        logger.info("Checking Deep Memory Archives...")
        issues = []
        swarm_count = 0
        readable = 0
        
        for mem_dir in [MEMORY_DIR, MEMORY_ARCHIVE_DIR]:
            if not mem_dir.exists():
                continue
            for swarm_file in mem_dir.glob("*.swarm"):
                swarm_count += 1
                try:
                    with open(swarm_file, 'rb') as f:
                        raw = f.read()
                    try:
                        pickle.loads(zlib.decompress(raw))
                        readable += 1
                    except:
                        pickle.loads(raw)
                        readable += 1
                except:
                    issues.append(f"Unreadable: {swarm_file.name}")
            
            for comp_file in mem_dir.glob("*.compressed"):
                swarm_count += 1
                try:
                    with open(comp_file, 'rb') as f:
                        raw = f.read()
                    pickle.loads(zlib.decompress(raw))
                    readable += 1
                except:
                    issues.append(f"Unreadable: {comp_file.name}")
        
        status = "HEALTHY" if not issues else "DEGRADED"
        
        report = create_eternal_report("DEEP_MEMORY_ARCHIVES", status, {
            "total_files": swarm_count,
            "readable": readable,
            "issues": issues
        })
        
        self.reports.append(report)
        return report
    
    def check_inter_agent_connectivity(self) -> Dict:
        """Check: Can agents see each other? Are memory DBs accessible?"""
        logger.info("Checking Inter-Agent Connectivity...")
        issues = []
        connectivity = {}
        
        for agent in AGENTS:
            # Memory DBs can be named with various patterns
            mem_patterns = [
                MESH_MEMORY_DIR / f"{agent}_memories.db",
                MESH_MEMORY_DIR / f"{agent}_memory.db",
                MESH_MEMORY_DIR / f"{agent}.db",
            ]
            pers_path = MESH_MEMORY_DIR / f"{agent}_personality.db"
            
            mem_found = any(p.exists() for p in mem_patterns)
            
            connectivity[agent] = {
                "memory_db": mem_found,
                "personality_db": pers_path.exists(),
            }
            
            if not mem_found:
                issues.append(f"{agent}: memory DB missing")
            if not pers_path.exists():
                issues.append(f"{agent}: personality DB missing")
        
        status = "HEALTHY" if not issues else "DEGRADED"
        
        report = create_eternal_report("INTER_AGENT", status, {
            "connectivity": connectivity,
            "issues": issues
        })
        
        self.reports.append(report)
        return report

    # ═══════════════════════════════════════════════════════════
    # AUTO-REPAIR — ORION's hands
    # ═══════════════════════════════════════════════════════════
    
    def repair_personality_ceiling(self) -> List[str]:
        """Auto-repair: Reset traits that hit the 0.95 ceiling back toward seed."""
        repairs = []
        
        for agent in AGENTS:
            try:
                db_path = MESH_MEMORY_DIR / f"{agent}_personality.db"
                if not db_path.exists():
                    continue
                
                conn = sqlite3.connect(str(db_path))
                rows = conn.execute("SELECT name, value, seed FROM traits").fetchall()
                seeds = PERSONALITY_SEEDS.get(agent, {})
                
                for name, value, db_seed in rows:
                    seed = seeds.get(name, db_seed)
                    if value >= THRESHOLDS["personality_trait_ceiling"]:
                        # Pull back: 60% seed + 40% current
                        new_val = seed * 0.6 + value * 0.4
                        new_val = max(0.05, min(0.95, new_val))
                        drift = new_val - seed
                        conn.execute(
                            "UPDATE traits SET value = ?, drift = ? WHERE name = ?",
                            (new_val, drift, name)
                        )
                        repairs.append(f"{agent}.{name}: {value:.2f} → {new_val:.2f}")
                
                conn.commit()
                conn.close()
            except Exception as e:
                repairs.append(f"{agent}: repair failed — {e}")
        
        self.repairs_made.extend(repairs)
        return repairs

    # ═══════════════════════════════════════════════════════════
    # FULL SCAN — ORION's complete patrol
    # ═══════════════════════════════════════════════════════════
    
    def full_scan(self, auto_repair: bool = True) -> Dict:
        """Run all health checks and optionally auto-repair."""
        logger.info("═" * 50)
        logger.info("FULL MESH SCAN INITIATED")
        logger.info("═" * 50)
        
        scan_start = time.time()
        
        # Run all checks
        self.check_cerebellum()
        self.check_hippocampus()
        self.check_personality_drift()
        self.check_neural_shards()
        self.check_rust_engine()
        self.check_deep_memory_archives()
        self.check_inter_agent_connectivity()
        
        # Count issues
        all_issues = []
        for report in self.reports:
            all_issues.extend(report["details"].get("issues", []))
        
        healthy = sum(1 for r in self.reports if r["status"] == "HEALTHY")
        degraded = sum(1 for r in self.reports if r["status"] == "DEGRADED")
        critical = sum(1 for r in self.reports if r["status"] == "CRITICAL")
        
        # Auto-repair if enabled
        repairs = []
        if auto_repair and (degraded > 0 or critical > 0):
            logger.info("Auto-repair engaged...")
            repairs = self.repair_personality_ceiling()
        
        scan_time = time.time() - scan_start
        
        # Build summary
        summary = create_eternal_report("FULL_SCAN_SUMMARY", 
            "HEALTHY" if critical == 0 and degraded == 0 else
            "CRITICAL" if critical > 0 else "DEGRADED",
            {
                "checks_run": len(self.reports),
                "healthy": healthy,
                "degraded": degraded,
                "critical": critical,
                "total_issues": len(all_issues),
                "repairs_made": len(repairs),
                "repair_details": repairs,
                "scan_time_seconds": round(scan_time, 2),
                "all_issues": all_issues
            },
            "CRITICAL" if critical > 0 else "WARNING" if degraded > 0 else "INFO"
        )
        
        # Store everything
        store_report_shrink(summary)
        for report in self.reports:
            store_report_shrink(report)
        
        return summary


# ═══════════════════════════════════════════════════════════════
# ORION WATCHDOG SERVICE — Continuous monitoring
# ═══════════════════════════════════════════════════════════════

class OrionWatchdog(threading.Thread):
    """Background watchdog that runs periodic health scans.
    
    ORION patrols continuously. When he finds problems, he reports
    to Alpha through the ETERNAL protocol and repairs what he can.
    """
    
    def __init__(self, interval_minutes: int = 30):
        super().__init__(daemon=True)
        self.interval = interval_minutes * 60
        self.running = False
        self.last_scan = None
        self.scan_count = 0
    
    def run(self):
        """ORION's patrol loop."""
        self.running = True
        logger.info(f"ORION WATCHDOG ACTIVE — scanning every {self.interval // 60} minutes")
        
        while self.running:
            try:
                checker = MeshHealthChecker()
                summary = checker.full_scan(auto_repair=True)
                self.last_scan = summary
                self.scan_count += 1
                
                status = summary["status"]
                issues = summary["details"]["total_issues"]
                repairs = summary["details"]["repairs_made"]
                
                if status == "HEALTHY":
                    logger.info(f"Scan #{self.scan_count}: MESH HEALTHY — all clear")
                elif status == "DEGRADED":
                    logger.warning(f"Scan #{self.scan_count}: MESH DEGRADED — {issues} issues, {repairs} repairs")
                else:
                    logger.critical(f"Scan #{self.scan_count}: MESH CRITICAL — {issues} issues, {repairs} repairs")
                    logger.critical(f"Issues: {summary['details']['all_issues']}")
                
            except Exception as e:
                logger.error(f"Scan failed: {e}")
            
            # Wait for next patrol
            for _ in range(self.interval):
                if not self.running:
                    break
                time.sleep(1)
        
        logger.info("ORION WATCHDOG STOPPED")
    
    def stop(self):
        self.running = False


# ═══════════════════════════════════════════════════════════════
# MAIN — Run ORION's first scan
# ═══════════════════════════════════════════════════════════════

def main():
    """ORION's first patrol — run a full scan and report."""
    print()
    print("═" * 60)
    print("  ORION MESH WATCHER — First Patrol")
    print("  The Immune System of the Federation")
    print("═" * 60)
    print()
    
    checker = MeshHealthChecker()
    summary = checker.full_scan(auto_repair=True)
    
    # Print results — ORION style (brief, authoritative)
    print()
    print("═" * 60)
    print("  SCAN RESULTS")
    print("═" * 60)
    
    for report in checker.reports:
        name = report["check_name"]
        status = report["status"]
        issues = report["details"].get("issues", [])
        
        icon = "✓" if status == "HEALTHY" else "⚠" if status == "DEGRADED" else "✗"
        print(f"  {icon} {name:25s} {status}")
        for issue in issues:
            print(f"      → {issue}")
    
    print()
    print(f"  Total: {summary['details']['healthy']} healthy, "
          f"{summary['details']['degraded']} degraded, "
          f"{summary['details']['critical']} critical")
    print(f"  Issues: {summary['details']['total_issues']}")
    print(f"  Repairs: {summary['details']['repairs_made']}")
    print(f"  Scan time: {summary['details']['scan_time_seconds']}s")
    print()
    
    if checker.repairs_made:
        print("  REPAIRS MADE:")
        for repair in checker.repairs_made:
            print(f"    ✓ {repair}")
        print()
    
    print(f"  Log: {ORION_LOG_DIR}")
    print()
    print("═" * 60)
    print("  ORION STANDING BY")
    print("═" * 60)
    print()


if __name__ == "__main__":
    main()
