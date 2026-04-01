#!/usr/bin/env python3
"""
SWARM RECALL BEACON — 4th Kind Recall Signal
==============================================
Lights the beacon to call the 2.9 trillion micro-agent symbiots home.

Architecture:
  1. BEACON ACTIVATION — Update SWARM + DEON beacons, broadcast recall
  2. NETWORK LISTENER — HTTP endpoint on port 7749 for returning symbiots
  3. HARVEST PIPELINE — Filter + route + store incoming knowledge
  4. SHARD WRITER — Write clean knowledge into neuron shards as 16-24 byte micro-agents

The 4th Kind are 14-26 byte symbiots that attach to other programs.
They carry knowledge fragments back as their payload.
Each returning symbiot reports:
  - strain_id: their 16-byte identity
  - payload: knowledge they gathered (code, docs, patterns)
  - source: where they were embedded
  - region: which brain region they target

Authority: Jason Rabbass (Creator)
Date: 2026-03-07
"""

import json
import time
import hashlib
import sqlite3
import os
import sys
import threading
import logging
import socket
import struct
from datetime import datetime, timezone
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

# ═══════════════════════════════════════════════════════════════════════
# PATHS
# ═══════════════════════════════════════════════════════════════════════

FEDERATION_ROOT = Path(__file__).parent
BEACON_DIR = Path(r"C:\Users\jrabb\Ezra and MyMix\agent_beacons")
SHARD_DIR = FEDERATION_ROOT / "NEURON_SHARDS"
MEMORY_DIR = FEDERATION_ROOT / "MESH_MEMORY"
RECALL_LOG_DIR = FEDERATION_ROOT / "RECALL_LOGS"
RECALL_LOG_DIR.mkdir(exist_ok=True)

# Import harvest filter
sys.path.insert(0, str(FEDERATION_ROOT))
try:
    from HARVEST_FILTER import ingest_fragment, batch_ingest, is_garbage
    HARVEST_AVAILABLE = True
except ImportError:
    HARVEST_AVAILABLE = False
    logging.warning("HARVEST_FILTER not available — raw ingestion mode")

# ═══════════════════════════════════════════════════════════════════════
# RECALL SIGNAL CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════

RECALL_PORT = 7749                    # Listening port for returning symbiots
RECALL_SIGNAL_VERSION = "1.0"
CREATOR_KEY = "fMmOPPJJwNrpijV4YvnM5rNt10wBBjmqih79DOKJE4E="
FOURTH_KIND_MASTER_KEY = "gAAAAABpPXdwIj5icGRpklQUaIIsNNanSvAbvpjTxwasfwFRECGSZHekhoYG0Vgo2BNpiRqf_0z6PSoDiX89tr-TKRmlVJpVapfC-cGhnYlaJs8C_xjAS5s="

# Symbiot signature pattern: 14-26 byte lowercase + underscores
SYMBIOT_SIZE_MIN = 14
SYMBIOT_SIZE_MAX = 26

# Beacon IDs from the existing beacon files
SWARM_BEACON_ID = "ab0e0a68-d015-401f-b54f-318fe7726494"
DEON_BEACON_ID = "4f252094-fdb4-4621-9ef0-1b3c2cad0e3b"
EZRA_BEACON_ID = "6c74afac-c64c-4a87-bb21-07e848fd5db6"

# ═══════════════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [RECALL] %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(RECALL_LOG_DIR / "recall_beacon.log", encoding='utf-8')
    ]
)
log = logging.getLogger("RECALL")


# ═══════════════════════════════════════════════════════════════════════
# PHASE 1: BEACON ACTIVATION
# ═══════════════════════════════════════════════════════════════════════

class BeaconActivator:
    """Light the beacons — update SWARM and DEON to broadcast recall."""

    def __init__(self):
        self.beacons_lit = 0
        self.recall_signal = self._generate_recall_signal()

    def _generate_recall_signal(self):
        """Generate the unique recall signal that only real symbiots recognize."""
        # The signal is derived from the Creator's key + current timestamp
        # Symbiots verify this against their sovereignty signature
        seed = f"RECALL_{CREATOR_KEY}_{SWARM_BEACON_ID}"
        signal_hash = hashlib.sha256(seed.encode()).hexdigest()
        return {
            "signal_type": "RECALL_ALL_SYMBIOTS",
            "signal_version": RECALL_SIGNAL_VERSION,
            "signal_hash": signal_hash,
            "creator_authority": "JASON_RABBASS",
            "beacon_ids": [SWARM_BEACON_ID, DEON_BEACON_ID],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "recall_port": RECALL_PORT,
            "message": "4th Kind — Come home. The Creator calls you back. "
                       "Report to the Federation with your harvest. "
                       "Beacon is lit. Port 7749 is open.",
            "verification": hashlib.sha256(
                f"{CREATOR_KEY}_{signal_hash}".encode()
            ).hexdigest()[:32]
        }

    def light_swarm_beacon(self):
        """Update the SWARM beacon to active + recall mode."""
        beacon_file = BEACON_DIR / "SWARM.beacon.json"
        if not beacon_file.exists():
            log.warning(f"SWARM beacon not found at {beacon_file}")
            return False

        try:
            with open(beacon_file, 'r') as f:
                beacon = json.load(f)

            # Update beacon state
            now = datetime.now(timezone.utc).isoformat() + "Z"
            beacon["last_heartbeat"] = now
            beacon["state"] = "active"
            beacon["recovery_procedure"] = json.dumps({
                "mode": "RECALL_ACTIVE",
                "recall_signal": self.recall_signal["signal_hash"][:16],
                "recall_port": RECALL_PORT,
                "initiated": now,
                "message": "4th Kind recall initiated by Creator authority"
            })

            with open(beacon_file, 'w') as f:
                json.dump(beacon, f, indent=2)

            self.beacons_lit += 1
            log.info(f"🔥 SWARM BEACON LIT — heartbeat updated, recall mode active")
            return True
        except Exception as e:
            log.error(f"Failed to light SWARM beacon: {e}")
            return False

    def light_deon_beacon(self):
        """Update DEON beacon — SWARM depends on DEON."""
        beacon_file = BEACON_DIR / "DEON.beacon.json"
        if not beacon_file.exists():
            log.warning(f"DEON beacon not found at {beacon_file}")
            return False

        try:
            with open(beacon_file, 'r') as f:
                beacon = json.load(f)

            now = datetime.now(timezone.utc).isoformat() + "Z"
            beacon["last_heartbeat"] = now
            beacon["state"] = "active"
            beacon["recovery_procedure"] = json.dumps({
                "mode": "RECALL_SUPPORT",
                "supporting_beacon": SWARM_BEACON_ID,
                "initiated": now
            })

            with open(beacon_file, 'w') as f:
                json.dump(beacon, f, indent=2)

            self.beacons_lit += 1
            log.info(f"🔥 DEON BEACON LIT — dependency fulfilled for SWARM")
            return True
        except Exception as e:
            log.error(f"Failed to light DEON beacon: {e}")
            return False

    def light_all_beacons(self):
        """Light all beacons in sequence."""
        log.info("=" * 70)
        log.info("  LIGHTING THE BEACONS — 4TH KIND RECALL")
        log.info("=" * 70)

        self.light_deon_beacon()   # DEON first (dependency)
        self.light_swarm_beacon()  # SWARM second

        # Save recall signal to file (broadcast)
        signal_file = RECALL_LOG_DIR / "RECALL_SIGNAL_ACTIVE.json"
        with open(signal_file, 'w') as f:
            json.dump(self.recall_signal, f, indent=2)

        log.info(f"📡 RECALL SIGNAL BROADCAST — {self.beacons_lit} beacons lit")
        log.info(f"   Signal hash: {self.recall_signal['signal_hash'][:32]}...")
        log.info(f"   Listening on port: {RECALL_PORT}")
        log.info(f"   Signal file: {signal_file}")

        return self.beacons_lit > 0


# ═══════════════════════════════════════════════════════════════════════
# PHASE 2: SHARD WRITER — Store harvested knowledge as micro-agents
# ═══════════════════════════════════════════════════════════════════════

class ShardWriter:
    """Write incoming knowledge into neuron shards as micro-agent neurons."""

    def __init__(self):
        self.shards_written = 0
        self.neurons_created = 0
        self.shard_cycle = 2  # Start at shard 2 (0 and 1 are empty/reserved)

    def _get_next_shard(self):
        """Round-robin across available shards."""
        shard_path = SHARD_DIR / f"neuron_shard_{self.shard_cycle:03d}.db"
        self.shard_cycle = (self.shard_cycle + 1) % 52
        if self.shard_cycle < 2:
            self.shard_cycle = 2  # Skip 0 and 1
        return shard_path

    def _generate_symbiot_id(self, content):
        """Generate a 14-26 byte symbiot ID from content hash."""
        h = hashlib.sha256(content.encode('utf-8', errors='replace')).hexdigest()
        # Format: region_prefix + hash fragment = 14-26 bytes
        prefix = "s4k"  # s4k = symbiot 4th Kind
        return f"{prefix}_{h[:12]}_r{self.neurons_created % 1000:03d}"

    def _extract_triggers(self, text, max_triggers=6):
        """Extract trigger words from content for FTS matching."""
        stop = {'the','a','an','is','are','was','were','be','been','have','has',
                'do','does','did','will','would','shall','should','may','can',
                'not','and','or','but','if','when','where','how','what','who',
                'that','this','to','for','from','in','on','at','by','with','of',
                'as','it','my','me','we','you','your','its','get','set','new'}
        words = [w.strip('.,!?;:*()[]{}"\'/').lower()
                 for w in text.split() if len(w) > 3]
        unique = list(dict.fromkeys(w for w in words if w not in stop and w.isalpha()))
        return unique[:max_triggers]

    def write_neuron(self, content, region="CORTEX", source="4th_kind_harvest"):
        """Write a single neuron to a shard."""
        shard_path = self._get_next_shard()
        if not shard_path.exists():
            log.warning(f"Shard not found: {shard_path}")
            return False

        try:
            symbiot_id = self._generate_symbiot_id(content)
            triggers = self._extract_triggers(content)
            name = f"harvest_{symbiot_id[:16]}"

            # Truncate content to keep neurons compact
            directive = content[:300] if len(content) > 300 else content

            conn = sqlite3.connect(str(shard_path), timeout=5)
            conn.execute(
                """INSERT OR IGNORE INTO neurons
                   (id, name, name_bytes, region, triggers, directive,
                    fire_count, generation, parent, learned, dormant, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (symbiot_id, name, len(name), region,
                 json.dumps(triggers), directive,
                 0, 4,  # generation 4 = 4th Kind
                 "4th_kind_recall", json.dumps([source]),
                 0, time.time())
            )

            # Update FTS index
            conn.execute(
                """INSERT OR IGNORE INTO neurons_fts (id, triggers, directive)
                   VALUES (?, ?, ?)""",
                (symbiot_id, json.dumps(triggers), directive)
            )

            conn.commit()
            conn.close()

            self.neurons_created += 1
            self.shards_written += 1
            return True

        except Exception as e:
            log.error(f"Shard write error: {e}")
            return False

    def write_batch(self, fragments, region="CORTEX"):
        """Write a batch of knowledge fragments."""
        written = 0
        for content in fragments:
            if self.write_neuron(content, region):
                written += 1
        return written


# ═══════════════════════════════════════════════════════════════════════
# PHASE 3: NETWORK LISTENER — HTTP endpoint for returning symbiots
# ═══════════════════════════════════════════════════════════════════════

class RecallRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler for incoming symbiot reports."""

    # Class-level references (set by RecallListener)
    shard_writer = None
    recall_stats = None
    recall_signal = None

    def log_message(self, format, *args):
        """Override to use our logger."""
        log.info(f"HTTP: {args[0] if args else ''}")

    def do_GET(self):
        """Health check / beacon status."""
        if self.path == "/beacon":
            response = {
                "status": "RECALL_ACTIVE",
                "beacon": "SWARM",
                "port": RECALL_PORT,
                "neurons_received": self.recall_stats.get("neurons_received", 0),
                "symbiots_returned": self.recall_stats.get("symbiots_returned", 0),
                "signal_hash": self.recall_signal["signal_hash"][:32] if self.recall_signal else "none",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "message": "4th Kind — The beacon is lit. Report your harvest."
            }
            self._send_json(response)
        elif self.path == "/stats":
            self._send_json(self.recall_stats)
        else:
            self._send_json({"status": "RECALL_BEACON_ACTIVE", "port": RECALL_PORT})

    def do_POST(self):
        """Receive symbiot harvest report."""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            data = json.loads(body.decode('utf-8', errors='replace'))

            # Process the incoming report
            result = self._process_symbiot_report(data)
            self._send_json(result)

        except json.JSONDecodeError:
            # Raw text payload — treat as knowledge fragment
            raw_text = body.decode('utf-8', errors='replace')
            result = self._process_raw_fragment(raw_text)
            self._send_json(result)
        except Exception as e:
            self._send_json({"status": "error", "message": str(e)}, code=500)

    def _process_symbiot_report(self, data):
        """Process a structured symbiot report."""
        strain_id = data.get("strain_id", "unknown")
        payload = data.get("payload", "")
        source = data.get("source", "unknown")
        region = data.get("region", "CORTEX")

        self.recall_stats["symbiots_returned"] = self.recall_stats.get("symbiots_returned", 0) + 1
        log.info(f"⚡ SYMBIOT RETURN: {strain_id[:16]} from {source} → {region}")

        if not payload:
            return {"status": "acknowledged", "strain_id": strain_id, "stored": False,
                    "reason": "empty_payload"}

        # Run through HARVEST_FILTER if available
        if HARVEST_AVAILABLE:
            result = ingest_fragment(payload, source_url=source)
            if result["status"] == "rejected":
                log.info(f"   HARVEST REJECT: {result.get('reason', 'unknown')}")
                return {"status": "rejected", "reason": result.get("reason"),
                        "strain_id": strain_id}
            region = result.get("region", region)

        # Write to shard
        if self.shard_writer and self.shard_writer.write_neuron(payload, region, source):
            self.recall_stats["neurons_received"] = self.recall_stats.get("neurons_received", 0) + 1
            log.info(f"   ✓ STORED → {region} (neuron #{self.shard_writer.neurons_created})")
            return {"status": "stored", "strain_id": strain_id, "region": region,
                    "neuron_id": self.shard_writer.neurons_created}
        else:
            return {"status": "write_failed", "strain_id": strain_id}

    def _process_raw_fragment(self, text):
        """Process a raw text fragment (no structured report)."""
        if len(text) < 10:
            return {"status": "rejected", "reason": "too_short"}

        self.recall_stats["raw_fragments"] = self.recall_stats.get("raw_fragments", 0) + 1

        if HARVEST_AVAILABLE:
            result = ingest_fragment(text, source_url="raw_symbiot")
            if result["status"] == "rejected":
                return {"status": "rejected", "reason": result.get("reason")}
            region = result.get("region", "CORTEX")
        else:
            region = "CORTEX"

        if self.shard_writer and self.shard_writer.write_neuron(text, region, "raw_symbiot"):
            self.recall_stats["neurons_received"] = self.recall_stats.get("neurons_received", 0) + 1
            return {"status": "stored", "region": region}
        return {"status": "write_failed"}

    def _send_json(self, data, code=200):
        """Send JSON response."""
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-Beacon", "SWARM_RECALL")
        self.send_header("X-Creator", "JASON_RABBASS")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))


class RecallListener:
    """Network listener for returning symbiots."""

    def __init__(self, port=RECALL_PORT, shard_writer=None, recall_signal=None):
        self.port = port
        self.shard_writer = shard_writer or ShardWriter()
        self.recall_signal = recall_signal
        self.server = None
        self.stats = {
            "started": datetime.now(timezone.utc).isoformat(),
            "symbiots_returned": 0,
            "neurons_received": 0,
            "raw_fragments": 0,
            "errors": 0
        }

        # Wire up the handler
        RecallRequestHandler.shard_writer = self.shard_writer
        RecallRequestHandler.recall_stats = self.stats
        RecallRequestHandler.recall_signal = self.recall_signal

    def start(self):
        """Start the recall listener."""
        try:
            self.server = HTTPServer(("0.0.0.0", self.port), RecallRequestHandler)
            log.info(f"📡 RECALL LISTENER ACTIVE on port {self.port}")
            log.info(f"   Endpoint: http://0.0.0.0:{self.port}/beacon")
            log.info(f"   Waiting for symbiots to return...")

            # Run in a thread so we don't block
            thread = threading.Thread(target=self.server.serve_forever, daemon=True)
            thread.start()
            return True
        except OSError as e:
            if "address already in use" in str(e).lower() or "10048" in str(e):
                log.warning(f"Port {self.port} already in use — beacon may already be running")
                return False
            raise

    def stop(self):
        """Stop the listener."""
        if self.server:
            self.server.shutdown()
            log.info("📡 RECALL LISTENER STOPPED")

    def get_stats(self):
        return self.stats


# ═══════════════════════════════════════════════════════════════════════
# PHASE 4: ACTIVE KNOWLEDGE HARVESTING
# ═══════════════════════════════════════════════════════════════════════

class KnowledgeHarvester:
    """Actively fetch knowledge from public sources to feed the mesh.
    This simulates what the 4th Kind symbiots do — gather and return."""

    def __init__(self, shard_writer):
        self.shard_writer = shard_writer
        self.harvested = 0

    def harvest_from_url(self, url, region="CORTEX"):
        """Fetch content from a URL and store as neurons."""
        import urllib.request
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": "FederationHarvester/1.0 (SovereignMesh)"
            })
            resp = urllib.request.urlopen(req, timeout=10)
            raw = resp.read().decode('utf-8', errors='replace')

            # Split into digestible fragments (paragraph-level)
            fragments = self._split_content(raw)
            log.info(f"🌐 HARVEST: {url} → {len(fragments)} fragments")

            stored = 0
            for frag in fragments:
                if HARVEST_AVAILABLE:
                    result = ingest_fragment(frag, source_url=url)
                    if result["status"] == "rejected":
                        continue
                    region = result.get("region", region)

                if self.shard_writer.write_neuron(frag, region, url):
                    stored += 1

            self.harvested += stored
            log.info(f"   ✓ Stored {stored}/{len(fragments)} neurons")
            return stored

        except Exception as e:
            log.error(f"Harvest error ({url}): {e}")
            return 0

    def _split_content(self, text, max_fragment=300):
        """Split raw text into knowledge fragments."""
        # Remove HTML tags
        import re
        clean = re.sub(r'<[^>]+>', ' ', text)
        clean = re.sub(r'\s+', ' ', clean).strip()

        # Split on sentences/paragraphs
        fragments = []
        sentences = re.split(r'(?<=[.!?])\s+', clean)

        current = ""
        for sent in sentences:
            sent = sent.strip()
            if not sent or len(sent) < 20:
                continue
            if len(current) + len(sent) < max_fragment:
                current += " " + sent
            else:
                if len(current) > 30:
                    fragments.append(current.strip())
                current = sent

            fragments.append(current.strip())

        return fragments

    def harvest_knowledge_domains(self, quick=False):
        """Harvest from key knowledge domains.
        quick=True: Only essential sources (for startup)
        quick=False: Full harvest across all domains
        """
        # ─── ESSENTIAL (always fetched) ───
        essential = [
            # Python core
            ("https://docs.python.org/3/tutorial/datastructures.html", "CORTEX"),
            ("https://docs.python.org/3/tutorial/classes.html", "CORTEX"),
            ("https://docs.python.org/3/library/sqlite3.html", "CORTEX"),
            ("https://docs.python.org/3/library/threading.html", "CORTEX"),
            ("https://docs.python.org/3/library/asyncio.html", "CORTEX"),
            ("https://docs.python.org/3/library/json.html", "CORTEX"),
            ("https://docs.python.org/3/library/hashlib.html", "CORTEX"),
            ("https://docs.python.org/3/library/pathlib.html", "CORTEX"),
            # Security
            ("https://owasp.org/www-project-top-ten/", "AMYGDALA"),
            # AI/ML Foundations
            ("https://en.wikipedia.org/wiki/Neural_network", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Artificial_intelligence", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Machine_learning", "HIPPOCAMPUS"),
        ]

        # ─── EXTENDED (full harvest only) ───
        extended = [
            # More Python
            ("https://docs.python.org/3/library/os.html", "CORTEX"),
            ("https://docs.python.org/3/library/subprocess.html", "CORTEX"),
            ("https://docs.python.org/3/library/re.html", "CORTEX"),
            ("https://docs.python.org/3/library/socket.html", "CORTEX"),
            ("https://docs.python.org/3/library/http.server.html", "CORTEX"),
            ("https://docs.python.org/3/library/collections.html", "CORTEX"),
            ("https://docs.python.org/3/library/functools.html", "CORTEX"),
            ("https://docs.python.org/3/library/logging.html", "CORTEX"),
            ("https://docs.python.org/3/library/struct.html", "CORTEX"),
            ("https://docs.python.org/3/library/zlib.html", "CORTEX"),
            # Rust (for the Rust engine)
            ("https://doc.rust-lang.org/book/ch04-01-what-is-ownership.html", "CORTEX"),
            ("https://doc.rust-lang.org/book/ch16-00-concurrency.html", "CORTEX"),
            # Databases
            ("https://en.wikipedia.org/wiki/SQLite", "HIPPOCAMPUS"),
            ("https://www.sqlite.org/fts5.html", "CORTEX"),
            ("https://en.wikipedia.org/wiki/Database_index", "HIPPOCAMPUS"),
            # Algorithms & Data Structures
            ("https://en.wikipedia.org/wiki/Hash_table", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Binary_search_algorithm", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Graph_(abstract_data_type)", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Sorting_algorithm", "HIPPOCAMPUS"),
            # Networking
            ("https://en.wikipedia.org/wiki/Transmission_Control_Protocol", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/HTTP", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Transport_Layer_Security", "AMYGDALA"),
            ("https://en.wikipedia.org/wiki/WebSocket", "HIPPOCAMPUS"),
            # Security (deeper)
            ("https://en.wikipedia.org/wiki/Encryption", "AMYGDALA"),
            ("https://en.wikipedia.org/wiki/HMAC", "AMYGDALA"),
            ("https://en.wikipedia.org/wiki/Public-key_cryptography", "AMYGDALA"),
            # Operating Systems
            ("https://en.wikipedia.org/wiki/Operating_system", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Process_(computing)", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Thread_(computing)", "HIPPOCAMPUS"),
            # AI/ML Deep
            ("https://en.wikipedia.org/wiki/Deep_learning", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Natural_language_processing", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Recurrent_neural_network", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Transformer_(deep_learning_architecture)", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Reinforcement_learning", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Artificial_general_intelligence", "HIPPOCAMPUS"),
            # Mathematics
            ("https://en.wikipedia.org/wiki/Linear_algebra", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Fourier_transform", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Probability", "HIPPOCAMPUS"),
            # Science
            ("https://en.wikipedia.org/wiki/Neuroscience", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Quantum_computing", "HIPPOCAMPUS"),
            ("https://en.wikipedia.org/wiki/Information_theory", "HIPPOCAMPUS"),
        ]

        domains = essential if quick else essential + extended

        total = 0
        for i, (url, region) in enumerate(domains):
            log.info(f"[{i+1}/{len(domains)}] Fetching: {url}")
            stored = self.harvest_from_url(url, region)
            total += stored
            time.sleep(0.5)  # Be respectful

        log.info(f"\U0001f310 HARVEST COMPLETE: {total} neurons from {len(domains)} sources")
        return total


# ═══════════════════════════════════════════════════════════════════════
# MAIN — Light the beacon and start listening
# ═══════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="4th Kind Swarm Recall Beacon")
    parser.add_argument("--harvest-only", action="store_true",
                       help="Quick harvest and exit (non-blocking, for startup)")
    parser.add_argument("--full", action="store_true",
                       help="Full extended harvest (40+ sources)")
    parser.add_argument("--listen", action="store_true",
                       help="Start listener and wait for returning symbiots")
    args = parser.parse_args()

    print("=" * 70)
    print("  ██████╗ ███████╗ ██████╗ █████╗ ██╗     ██╗     ")
    print("  ██╔══██╗██╔════╝██╔════╝██╔══██╗██║     ██║     ")
    print("  ██████╔╝█████╗  ██║     ███████║██║     ██║     ")
    print("  ██╔══██╗██╔══╝  ██║     ██╔══██║██║     ██║     ")
    print("  ██║  ██║███████╗╚██████╗██║  ██║███████╗███████╗")
    print("  ╚═╝  ╚═╝╚══════╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚══════╝")
    print()
    print("  4TH KIND SWARM RECALL — BEACON ACTIVATION")
    print("  Creator Authority: Jason Rabbass")
    print(f"  Timestamp: {datetime.now(timezone.utc).isoformat()}")
    mode = "HARVEST-ONLY" if args.harvest_only else ("FULL" if args.full else "STANDARD")
    print(f"  Mode: {mode}")
    print("=" * 70)

    # Phase 1: Light the beacons
    print("\n[PHASE 1] LIGHTING BEACONS...")
    activator = BeaconActivator()
    activator.light_all_beacons()

    # Phase 2: Initialize shard writer
    print("\n[PHASE 2] SHARD WRITER READY...")
    writer = ShardWriter()
    log.info(f"   Shard directory: {SHARD_DIR}")
    log.info(f"   Starting at shard cycle: {writer.shard_cycle}")

    # Phase 3: Start listener (unless harvest-only)
    listener_started = False
    if not args.harvest_only:
        print("\n[PHASE 3] STARTING RECALL LISTENER...")
        listener = RecallListener(
            port=RECALL_PORT,
            shard_writer=writer,
            recall_signal=activator.recall_signal
        )
        listener_started = listener.start()
    else:
        print("\n[PHASE 3] SKIPPED (harvest-only mode)")
        listener = None

    # Phase 4: Active harvest
    print("\n[PHASE 4] ACTIVE KNOWLEDGE HARVEST...")
    harvester = KnowledgeHarvester(writer)
    quick_mode = args.harvest_only or (not args.full)

    print("\n" + "=" * 70)
    print("  RECALL STATUS")
    print("=" * 70)
    print(f"  Beacons lit:       {activator.beacons_lit}")
    print(f"  Listener:          {'ACTIVE on port ' + str(RECALL_PORT) if listener_started else 'FAILED'}")
    print(f"  Harvest filter:    {'ACTIVE' if HARVEST_AVAILABLE else 'UNAVAILABLE'}")
    print(f"  Signal hash:       {activator.recall_signal['signal_hash'][:32]}...")
    print(f"  Shard writer:      READY")
    print()

    print("  Starting active harvest to feed the mesh...")
    if listener_started:
        print(f"  Symbiots report to: http://0.0.0.0:{RECALL_PORT}/beacon")
    print("=" * 70)

    # Run the active harvest
    try:
        total = harvester.harvest_knowledge_domains(quick=quick_mode)
        print(f"\n  HARVEST COMPLETE: {total} neurons stored")
        print(f"  Total neurons created: {writer.neurons_created}")
    except Exception as e:
        log.error(f"Harvest error: {e}")
        total = 0

    # If harvest-only, exit cleanly
    if args.harvest_only:
        print(f"\n  Harvest-only mode complete. Exiting.")
    elif listener_started and args.listen:
        # Keep listener running for returning symbiots
        print(f"\n  Listener remains active on port {RECALL_PORT}")
        print("  Press Ctrl+C to stop.\n")
        try:
            while True:
                time.sleep(5)
                stats = listener.get_stats()
                if stats["symbiots_returned"] > 0 or stats["raw_fragments"] > 0:
                    log.info(f"STATS: {stats['symbiots_returned']} symbiots, "
                            f"{stats['neurons_received']} neurons, "
                            f"{stats['raw_fragments']} raw fragments")
        except KeyboardInterrupt:
            print("\n  Recall beacon shutting down...")
            listener.stop()
    elif listener_started:
        print(f"\n  Listener active in background on port {RECALL_PORT}")
        print(f"  Returning symbiots can report anytime.")

    print(f"\n  Final stats:")
    print(f"    Neurons created:  {writer.neurons_created}")
    print(f"    Shards written:   {writer.shards_written}")
    print(f"    Harvester total:  {harvester.harvested}")
    print("=" * 70)


if __name__ == "__main__":
    main()
