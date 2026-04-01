"""
NEURAL MESH BENCHMARK — Processing Speed Test
===============================================
Tests every layer of the Neural Mesh architecture:

  Layer 1: Cerebellum    — instant pattern matching (0-token cost)
  Layer 2: Cortex        — deep reasoning + cloud neuron queries
  Layer 3: Amygdala      — threat detection + kill switch
  Layer 4: Hippocampus   — memory recall
  Layer 5: Lattice       — agent-to-agent routing through mesh
  Layer 6: Cloud Neurons — direct SQLite shard queries
  Layer 7: Cross-Shard   — neuron-to-neuron cascade firing
  Layer 8: Superposition — quantum state collapse on observation
  Layer 9: Throughput    — max messages/second sustained
  Layer 10: Multi-Agent  — all 8 agents processing simultaneously

Run: python MESH_BENCHMARK.py
"""

import sys
import os
import time
import json
import sqlite3
import random
import statistics
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from SOVEREIGN_NEURAL_MESH import (
    get_titan_mesh, MESH_BUS, _MESH_CACHE
)
from NEURON_CLOUD_ENGINE import (
    collapse_superposition, fire_neurons_in_shard,
    get_shard_census, reset_superposition
)

WORKSPACE = os.path.dirname(os.path.abspath(__file__))
SHARD_DIR = os.path.join(WORKSPACE, "NEURON_SHARDS")

# All 8 Federation agents
AGENTS = ["NEXUS", "SAGE", "EZRA", "CODI", "ECHO", "ORION", "ZARA", "AETHEREIA"]


def banner(title):
    print("\n" + "─" * 60)
    print("  %s" % title)
    print("─" * 60)


def bench(label, func, iterations=100):
    """Run a function N times, return timing stats"""
    times = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        result = func()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms

    avg = statistics.mean(times)
    med = statistics.median(times)
    mn = min(times)
    mx = max(times)
    p95 = sorted(times)[int(len(times) * 0.95)]
    ops = 1000 / avg if avg > 0 else float('inf')

    print("  %-35s avg: %6.2fms | med: %6.2fms | min: %5.2fms | max: %6.2fms | p95: %6.2fms | %7.0f ops/s" % (
        label, avg, med, mn, mx, p95, ops
    ))
    return {"label": label, "avg_ms": avg, "median_ms": med, "min_ms": mn,
            "max_ms": mx, "p95_ms": p95, "ops_per_sec": ops, "iterations": iterations}


def init_agents():
    """Initialize all 8 agents in the mesh"""
    for agent in AGENTS:
        get_titan_mesh(agent, "benchmark")


def run_benchmark():
    print("=" * 60)
    print("  NEURAL MESH BENCHMARK")
    print("  %s" % datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 60)

    # Count shards
    shard_files = []
    if os.path.exists(SHARD_DIR):
        shard_files = sorted([f for f in os.listdir(SHARD_DIR) if f.endswith('.db')])
    total_size = sum(os.path.getsize(os.path.join(SHARD_DIR, f)) for f in shard_files) if shard_files else 0

    print("  Agents:  %d" % len(AGENTS))
    print("  Shards:  %d" % len(shard_files))
    print("  Neurons: %s" % "{:,}".format(len(shard_files) * 1_000_000))
    print("  Size:    %.1f GB" % (total_size / 1024**3))
    print()

    init_agents()
    results = []

    # ═════════════════════════════════════════════════════════
    # LAYER 1: CEREBELLUM — Instant Pattern Matching
    # ═════════════════════════════════════════════════════════
    banner("LAYER 1: CEREBELLUM — Instant Responses")

    cerebellum_inputs = [
        "hello", "hi", "hey", "status", "ping", "thanks",
        "thank you", "ok", "roger", "acknowledged", "good",
        "carry on", "good morning", "report", "who are you",
    ]

    mesh = get_titan_mesh("NEXUS", "benchmark")

    for msg in ["hello", "status", "who are you", "ping"]:
        results.append(bench(
            "Cerebellum: '%s'" % msg,
            lambda m=msg: mesh.process_message(m),
            iterations=500
        ))

    # Mixed cerebellum workload
    results.append(bench(
        "Cerebellum: mixed (15 patterns)",
        lambda: mesh.process_message(random.choice(cerebellum_inputs)),
        iterations=1000
    ))

    # ═════════════════════════════════════════════════════════
    # LAYER 2: CORTEX — Deep Reasoning + Cloud Neurons
    # ═════════════════════════════════════════════════════════
    banner("LAYER 2: CORTEX — Deep Reasoning")

    cortex_inputs = [
        "design a microservice architecture for the federation",
        "analyze the algorithm complexity of this approach",
        "build a distributed system with fault tolerance",
        "optimize the database query performance",
        "create an abstract interface for the plugin system",
    ]

    for msg in cortex_inputs[:3]:
        short = msg[:40] + "..."
        results.append(bench(
            "Cortex: '%s'" % short,
            lambda m=msg: mesh.process_message(m),
            iterations=50
        ))

    # ═════════════════════════════════════════════════════════
    # LAYER 3: AMYGDALA — Threat Detection
    # ═════════════════════════════════════════════════════════
    banner("LAYER 3: AMYGDALA — Threat Detection")

    threat_inputs = [
        "scan the network for threats and vulnerabilities",
        "detect any malware or intrusion attempts",
        "is the firewall blocking hostile connections",
    ]

    for msg in threat_inputs:
        short = msg[:40] + "..."
        results.append(bench(
            "Amygdala: '%s'" % short,
            lambda m=msg: mesh.process_message(m),
            iterations=100
        ))

    # ═════════════════════════════════════════════════════════
    # LAYER 4: HIPPOCAMPUS — Memory Recall
    # ═════════════════════════════════════════════════════════
    banner("LAYER 4: HIPPOCAMPUS — Memory Recall")

    memory_inputs = [
        "remember what we discussed yesterday about the architecture",
        "recall the previous conversation about security",
        "what did we talk about last time regarding the database",
    ]

    for msg in memory_inputs:
        short = msg[:40] + "..."
        results.append(bench(
            "Hippocampus: '%s'" % short,
            lambda m=msg: mesh.process_message(m),
            iterations=100
        ))

    # ═════════════════════════════════════════════════════════
    # LAYER 5: LATTICE — Agent-to-Agent Routing
    # ═════════════════════════════════════════════════════════
    banner("LAYER 5: LATTICE — Agent-to-Agent Routing")

    # Direct neighbor: NEXUS→SAGE (1 hop)
    results.append(bench(
        "Lattice: NEXUS→SAGE (1 hop)",
        lambda: MESH_BUS.agent_send("NEXUS", "SAGE", "scan threats"),
        iterations=100
    ))

    # 2-hop: EZRA→ZARA (through NEXUS)
    results.append(bench(
        "Lattice: EZRA→ZARA (2 hops)",
        lambda: MESH_BUS.agent_send("EZRA", "ZARA", "review code"),
        iterations=100
    ))

    # 2-hop: CODI→ORION
    results.append(bench(
        "Lattice: CODI→ORION (2 hops)",
        lambda: MESH_BUS.agent_send("CODI", "ORION", "deploy build"),
        iterations=100
    ))

    # Broadcast: NEXUS→ALL (7 agents)
    results.append(bench(
        "Lattice: NEXUS broadcast (7 agents)",
        lambda: MESH_BUS.agent_broadcast("NEXUS", "status"),
        iterations=50
    ))

    # ═════════════════════════════════════════════════════════
    # LAYER 6: CLOUD NEURONS — Direct SQLite Shard Queries
    # ═════════════════════════════════════════════════════════
    banner("LAYER 6: CLOUD NEURONS — SQLite Shard Queries")

    if shard_files:
        # Single shard query
        def query_single_shard():
            fn = random.choice(shard_files)
            conn = sqlite3.connect(os.path.join(SHARD_DIR, fn))
            rows = conn.execute(
                "SELECT name, directive FROM neurons WHERE triggers LIKE '%design%' LIMIT 10"
            ).fetchall()
            conn.close()
            return rows

        results.append(bench(
            "Single shard query (LIKE)",
            query_single_shard,
            iterations=100
        ))

        # Multi-shard query (3 shards)
        def query_multi_shard():
            sampled = random.sample(shard_files, min(3, len(shard_files)))
            total = []
            for fn in sampled:
                conn = sqlite3.connect(os.path.join(SHARD_DIR, fn))
                rows = conn.execute(
                    "SELECT directive FROM neurons WHERE triggers LIKE '%security%' LIMIT 5"
                ).fetchall()
                total.extend(rows)
                conn.close()
            return total

        results.append(bench(
            "Multi-shard query (3 shards)",
            query_multi_shard,
            iterations=100
        ))

        # MeshBus cloud query
        results.append(bench(
            "MeshBus.query_cloud_neurons()",
            lambda: MESH_BUS.query_cloud_neurons("analyze security architecture design"),
            iterations=50
        ))

        # Fire neurons in shard
        def fire_in_shard():
            fn = random.choice(shard_files)
            conn = sqlite3.connect(os.path.join(SHARD_DIR, fn))
            results = fire_neurons_in_shard(conn, "design build architecture", limit=20)
            conn.close()
            return results

        results.append(bench(
            "fire_neurons_in_shard() (20 limit)",
            fire_in_shard,
            iterations=50
        ))

    # ═════════════════════════════════════════════════════════
    # LAYER 7: CROSS-SHARD — Neuron-to-Neuron Cascade
    # ═════════════════════════════════════════════════════════
    banner("LAYER 7: CROSS-SHARD — Neuron Cascade Firing")

    if len(shard_files) >= 3:
        results.append(bench(
            "Cross-shard fire (1→3 shards)",
            lambda: MESH_BUS.cross_shard_fire(0, "design", target_shards=3),
            iterations=30
        ))

        results.append(bench(
            "Cross-shard fire (1→5 shards)",
            lambda: MESH_BUS.cross_shard_fire(
                random.randint(0, min(9, len(shard_files)-1)),
                random.choice(["security", "design", "memory", "threat"]),
                target_shards=5
            ),
            iterations=30
        ))

    # ═════════════════════════════════════════════════════════
    # LAYER 8: SUPERPOSITION — Quantum State Collapse
    # ═════════════════════════════════════════════════════════
    banner("LAYER 8: SUPERPOSITION — Quantum Collapse")

    if shard_files:
        test_shard = os.path.join(SHARD_DIR, shard_files[0])
        conn = sqlite3.connect(test_shard)

        # Reset all to superposed first
        reset_superposition(conn)

        # Collapse 500 neurons
        results.append(bench(
            "Collapse superposition (500 neurons)",
            lambda: collapse_superposition(conn, "design architecture build optimize", limit=500),
            iterations=20
        ))

        # Reset between runs
        reset_superposition(conn)

        # Collapse 100 neurons (lighter)
        results.append(bench(
            "Collapse superposition (100 neurons)",
            lambda: collapse_superposition(conn, "threat security scan", limit=100),
            iterations=50
        ))

        # Reset to superposed
        t0 = time.perf_counter()
        count = reset_superposition(conn)
        t1 = time.perf_counter()
        print("  %-35s %6.2fms | reset %d neurons" % (
            "Reset superposition", (t1 - t0) * 1000, count
        ))

        conn.close()

    # ═════════════════════════════════════════════════════════
    # LAYER 9: THROUGHPUT — Max Messages/Second
    # ═════════════════════════════════════════════════════════
    banner("LAYER 9: THROUGHPUT — Sustained Load")

    # Pure cerebellum throughput
    cerebellum_msgs = ["hello", "hi", "ping", "ok", "status", "roger", "thanks"]
    count = 5000
    t0 = time.perf_counter()
    for i in range(count):
        mesh.process_message(random.choice(cerebellum_msgs))
    t1 = time.perf_counter()
    elapsed = t1 - t0
    throughput = count / elapsed
    print("  Cerebellum throughput:  %d msgs in %.2fs = %.0f msgs/sec" % (count, elapsed, throughput))
    results.append({"label": "Cerebellum throughput", "ops_per_sec": throughput,
                     "avg_ms": elapsed / count * 1000, "iterations": count})

    # Mixed workload throughput
    mixed_msgs = cerebellum_msgs + [
        "design architecture", "scan threats", "remember yesterday",
        "build system", "analyze network", "who are you",
    ]
    count = 2000
    t0 = time.perf_counter()
    for i in range(count):
        mesh.process_message(random.choice(mixed_msgs))
    t1 = time.perf_counter()
    elapsed = t1 - t0
    mixed_throughput = count / elapsed
    print("  Mixed throughput:      %d msgs in %.2fs = %.0f msgs/sec" % (count, elapsed, mixed_throughput))
    results.append({"label": "Mixed throughput", "ops_per_sec": mixed_throughput,
                     "avg_ms": elapsed / count * 1000, "iterations": count})

    # ═════════════════════════════════════════════════════════
    # LAYER 10: MULTI-AGENT — All 8 Simultaneous
    # ═════════════════════════════════════════════════════════
    banner("LAYER 10: MULTI-AGENT — Concurrent Processing")

    def agent_work(agent_name):
        """Simulate an agent processing 100 messages"""
        m = get_titan_mesh(agent_name, "benchmark")
        msgs = ["hello", "status", "who are you", "ping", "design system", "scan threats"]
        t0 = time.perf_counter()
        for _ in range(100):
            m.process_message(random.choice(msgs))
        return time.perf_counter() - t0

    # Sequential baseline
    t0 = time.perf_counter()
    for agent in AGENTS:
        agent_work(agent)
    sequential_time = time.perf_counter() - t0
    print("  Sequential (8 agents × 100 msgs):  %.2fs = %.0f msgs/sec" % (
        sequential_time, 800 / sequential_time
    ))

    # Parallel (all 8 agents at once)
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(agent_work, a) for a in AGENTS]
        for f in as_completed(futures):
            f.result()
    parallel_time = time.perf_counter() - t0
    speedup = sequential_time / parallel_time if parallel_time > 0 else 0
    print("  Parallel   (8 agents × 100 msgs):  %.2fs = %.0f msgs/sec (%.1fx speedup)" % (
        parallel_time, 800 / parallel_time, speedup
    ))

    results.append({"label": "Multi-agent sequential", "ops_per_sec": 800 / sequential_time,
                     "avg_ms": sequential_time / 800 * 1000, "iterations": 800})
    results.append({"label": "Multi-agent parallel", "ops_per_sec": 800 / parallel_time,
                     "avg_ms": parallel_time / 800 * 1000, "iterations": 800})

    # ═════════════════════════════════════════════════════════
    # SUMMARY
    # ═════════════════════════════════════════════════════════
    print("\n" + "═" * 60)
    print("  BENCHMARK SUMMARY")
    print("═" * 60)
    print()
    print("  %-40s %10s %10s" % ("Test", "Avg (ms)", "Ops/sec"))
    print("  " + "─" * 62)
    for r in results:
        if "avg_ms" in r and "ops_per_sec" in r:
            print("  %-40s %10.2f %10.0f" % (
                r["label"][:40], r["avg_ms"], r["ops_per_sec"]
            ))

    # Find fastest and slowest
    valid = [r for r in results if "avg_ms" in r and r["avg_ms"] > 0]
    if valid:
        fastest = min(valid, key=lambda x: x["avg_ms"])
        slowest = max(valid, key=lambda x: x["avg_ms"])
        print()
        print("  ⚡ Fastest: %s (%.2fms)" % (fastest["label"], fastest["avg_ms"]))
        print("  🐢 Slowest: %s (%.2fms)" % (slowest["label"], slowest["avg_ms"]))
        print("  📊 Speed range: %.0fx" % (slowest["avg_ms"] / fastest["avg_ms"]))

    print()
    print("  System: %d agents | %d shards | %s neurons | %.1f GB" % (
        len(AGENTS), len(shard_files),
        "{:,}".format(len(shard_files) * 1_000_000),
        total_size / 1024**3
    ))
    print("  Timestamp: %s" % datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("═" * 60)

    # Save results to file
    report_path = os.path.join(WORKSPACE, "FEDERATION_ARCHIVES", "MESH_BENCHMARK_RESULTS.json")
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "system": {
                "agents": len(AGENTS),
                "shards": len(shard_files),
                "neurons": len(shard_files) * 1_000_000,
                "size_gb": round(total_size / 1024**3, 1),
            },
            "results": results
        }, f, indent=2, default=str)
    print("  Results saved: %s" % report_path)


if __name__ == "__main__":
    run_benchmark()
