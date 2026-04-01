"""
CODEX MEMORY CORE — Associative Recall Engine
Uses Ezra Shrink Tech: ETERNAL protocol + Date Chunking + Keyword Indexing

SHRINK TECH FLOW:
  STORE:  Full text → extract keywords + summary → zlib compress full text → store SHRUNK
  RECALL: Query keywords → find matches → decompress (EXPAND) relevant memories → return
  DONE:   Memories stay SHRUNK in the DB — only expanded when actively recalled

Memories work like the human brain: keywords, phrases, and date ranges
trigger relevant memories back to the forefront — not everything loads at once.

Reconstructed from CODEX_MEMORY.cpython-38.pyc blueprint.
"""

import sqlite3
import json
import zlib
import pickle
import hashlib
import re
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class CodexMemoryCore:
    """
    Sovereign Memory System for Codi.
    - Ezra Shrink Tech: content stored COMPRESSED, expanded only on recall
    - SQLite indexed store with keyword search (keywords are the index, not the content)
    - Date chunking (memories grouped by time periods)
    - Importance scoring (0.0 - 1.0)
    - Associative recall: only relevant memories surface and expand
    - ETERNAL protocol structure for each memory entry
    """

    def __init__(self, db_path=r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\CODEX_MEMORY.db"):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self):
        """Initialize the SQLite Memory Store"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    date_chunk TEXT NOT NULL,
                    role TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    keywords TEXT NOT NULL,
                    category TEXT DEFAULT 'conversation',
                    tags TEXT DEFAULT '',
                    importance REAL DEFAULT 0.5,
                    shrunk BLOB NOT NULL,
                    eternal_hash TEXT
                )
            """)

            # Index for fast keyword and date recall
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_keywords ON memories(keywords)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_date_chunk ON memories(date_chunk)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_importance ON memories(importance)")

            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[MEMORY ERROR] DB init failed: {e}")

    # =========================================================================
    # EZRA SHRINK TECH — Core Compression Engine
    # =========================================================================

    @staticmethod
    def _shrink(text):
        """SHRINK: Compress full text into compact BLOB (Ezra Shrink Tech)."""
        return zlib.compress(text.encode('utf-8'), level=9)

    @staticmethod
    def _expand(shrunk_blob):
        """EXPAND: Decompress BLOB back to full text (reverse shrink on recall)."""
        return zlib.decompress(shrunk_blob).decode('utf-8')

    @staticmethod
    def _extract_keywords(text):
        """Extract meaningful keywords from text — the searchable index, not the content itself."""
        noise = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'shall', 'can',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
            'as', 'into', 'through', 'during', 'before', 'after', 'above',
            'below', 'between', 'out', 'off', 'over', 'under', 'again',
            'further', 'then', 'once', 'here', 'there', 'when', 'where',
            'why', 'how', 'all', 'both', 'each', 'few', 'more', 'most',
            'other', 'some', 'such', 'no', 'not', 'only', 'own', 'same',
            'so', 'than', 'too', 'very', 'just', 'because', 'but', 'and',
            'or', 'if', 'while', 'about', 'up', 'that', 'this', 'it',
            'i', 'me', 'my', 'you', 'your', 'he', 'she', 'we', 'they',
            'what', 'which', 'who', 'whom', 'its', 'his', 'her', 'our',
            'their', 'am', 'im', 'dont', 'cant', 'wont', 'also', 'get',
        }
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        keywords = [w for w in words if w not in noise]
        seen = set()
        unique = []
        for w in keywords:
            if w not in seen:
                seen.add(w)
                unique.append(w)
        return unique

    @staticmethod
    def _make_summary(text, max_len=80):
        """Create a short summary for quick preview (stays uncompressed as index)."""
        clean = text.replace('\n', ' ').strip()
        if len(clean) <= max_len:
            return clean
        return clean[:max_len] + "..."

    # --- ETERNAL Protocol ---
    @staticmethod
    def _date_chunk(timestamp_str):
        """Group memories by date chunk (YYYY-MM-DD) for Ezra Date Chunking."""
        try:
            dt = datetime.fromisoformat(timestamp_str)
            return dt.strftime("%Y-%m-%d")
        except:
            return datetime.now().strftime("%Y-%m-%d")

    @staticmethod
    def _eternal_hash(content):
        """ETERNAL protocol verification hash."""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]

    # =========================================================================
    # STORE — Shrink and save
    # =========================================================================

    def store(self, role, content, category='conversation', importance=0.5, tags=''):
        """
        Store a memory using Ezra Shrink Tech.
        Full content is COMPRESSED (shrunk) — only keywords + summary stay readable.
        """
        try:
            now = datetime.now().isoformat()
            date_chunk = self._date_chunk(now)
            keywords = ' '.join(self._extract_keywords(content))
            summary = self._make_summary(content)
            eternal_hash = self._eternal_hash(content)

            # === SHRINK: Compress full content ===
            shrunk = self._shrink(content)

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO memories (timestamp, date_chunk, role, summary, keywords, category, tags, importance, shrunk, eternal_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (now, date_chunk, role, summary, keywords, category, tags, importance, shrunk, eternal_hash))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[MEMORY ERROR] Store failed: {e}")

    # =========================================================================
    # RECALL — Find relevant memories, EXPAND only those
    # =========================================================================

    def recall(self, query, limit=5, date_from=None, date_to=None):
        """
        Recall memories triggered by keywords, phrases, or date range.
        Like the human brain: a keyword brings the relevant memory forward.

        FLOW: Search keywords (fast, shrunk) → EXPAND only matched memories → return full text
        After caller is done, memories stay SHRUNK in the DB.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            query_words = self._extract_keywords(query)
            if not query_words:
                # No meaningful keywords — return most recent (expand them)
                cursor.execute(
                    "SELECT timestamp, role, shrunk, importance FROM memories ORDER BY timestamp DESC LIMIT ?",
                    (limit,)
                )
                rows = cursor.fetchall()
                conn.close()
                results = []
                for r in rows:
                    # === EXPAND: Decompress on recall ===
                    content = self._expand(r[2])
                    results.append({"timestamp": r[0], "role": r[1], "content": content, "importance": r[3], "relevance": 0})
                return results

            # Build associative search against keywords and summary (both stay uncompressed)
            conditions = []
            params = []

            keyword_clauses = []
            for word in query_words:
                keyword_clauses.append("keywords LIKE ?")
                params.append(f"%{word}%")

            summary_clauses = []
            for word in query_words:
                summary_clauses.append("summary LIKE ?")
                params.append(f"%{word}%")

            conditions.append(f"({' OR '.join(keyword_clauses)} OR {' OR '.join(summary_clauses)})")

            # Date range filtering (Date Chunking)
            if date_from:
                conditions.append("date_chunk >= ?")
                params.append(date_from)
            if date_to:
                conditions.append("date_chunk <= ?")
                params.append(date_to)

            where = " AND ".join(conditions)
            sql = f"""
                SELECT timestamp, role, shrunk, keywords, importance
                FROM memories
                WHERE {where}
                ORDER BY importance DESC, timestamp DESC
                LIMIT ?
            """
            params.append(limit * 2)  # Fetch extra for ranking

            cursor.execute(sql, params)
            rows = cursor.fetchall()
            conn.close()

            # === EXPAND: Decompress matched memories and score by relevance ===
            results = []
            for row in rows:
                expanded_content = self._expand(row[2])  # EXPAND from shrunk BLOB
                content_words = set(self._extract_keywords(expanded_content))
                overlap = len(set(query_words) & content_words)
                results.append({
                    "timestamp": row[0],
                    "role": row[1],
                    "content": expanded_content,  # Full text, expanded
                    "importance": row[4],
                    "relevance": overlap
                })

            # Sort by relevance then importance
            results.sort(key=lambda x: (x['relevance'], x['importance']), reverse=True)
            return results[:limit]

        except Exception as e:
            print(f"[MEMORY ERROR] Recall failed: {e}")
            return []

    # =========================================================================
    # GET_SUMMARY — Expand only critical memories for system prompt
    # =========================================================================

    def get_summary(self):
        """
        Returns high-level summary for system prompt injection.
        Only the most important memories — expanded briefly, then shrunk again.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                "SELECT shrunk FROM memories WHERE importance > 0.8 ORDER BY timestamp DESC LIMIT 3"
            )
            top_mems = cursor.fetchall()
            conn.close()

            if top_mems:
                summaries = []
                for m in top_mems:
                    # EXPAND briefly for summary, then discard (stays shrunk in DB)
                    expanded = self._expand(m[0])
                    summaries.append(expanded[:200])
                return "\n".join(summaries)
            return "No critical memories yet."

        except Exception as e:
            return f"[MEMORY ERROR] Summary failed: {e}"

    # =========================================================================
    # INGEST — Import old swarm pickle memories (shrink on import)
    # =========================================================================

    def ingest_swarm(self, swarm_path):
        """Import memories from old codex_core.swarm pickle file — SHRINK each one on import."""
        try:
            if not os.path.exists(swarm_path):
                print(f"[MEMORY] Swarm file not found: {swarm_path}")
                return 0

            with open(swarm_path, 'rb') as f:
                history = pickle.load(f)

            if not isinstance(history, list):
                print("[MEMORY] Invalid swarm format")
                return 0

            count = 0
            for msg in history:
                if not isinstance(msg, dict):
                    continue
                role = msg.get('role', 'unknown')
                content = msg.get('content', '')
                if not content or role == 'system':
                    continue

                # Auto-score importance
                importance = 0.5
                if role == 'user':
                    importance = 0.6
                if len(content) > 500:
                    importance = 0.7
                if any(kw in content.lower() for kw in ['codex', 'sovereign', 'federation', 'nexus', 'jason', 'creator', 'mission', 'ethos']):
                    importance = 0.85

                # Store will SHRINK the content automatically
                self.store(role, content, category='conversation', importance=importance)
                count += 1

            print(f"[MEMORY] Ingested {count} memories from swarm (all SHRUNK)")
            return count

        except Exception as e:
            print(f"[MEMORY ERROR] Ingest failed: {e}")
            return 0

    # =========================================================================
    # STATS
    # =========================================================================

    def stats(self):
        """Return memory statistics including compression ratio."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM memories")
            total = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(DISTINCT date_chunk) FROM memories")
            chunks = cursor.fetchone()[0]
            cursor.execute("SELECT COUNT(*) FROM memories WHERE importance > 0.8")
            critical = cursor.fetchone()[0]
            # Compression stats
            cursor.execute("SELECT SUM(LENGTH(shrunk)), SUM(LENGTH(summary)) FROM memories")
            row = cursor.fetchone()
            shrunk_bytes = row[0] or 0
            summary_bytes = row[1] or 0
            conn.close()
            return {
                "total": total,
                "date_chunks": chunks,
                "critical": critical,
                "shrunk_bytes": shrunk_bytes,
                "index_bytes": summary_bytes
            }
        except:
            return {"total": 0, "date_chunks": 0, "critical": 0, "shrunk_bytes": 0, "index_bytes": 0}


# --- Self-test ---
if __name__ == "__main__":
    # Delete old DB to re-ingest with proper shrink tech
    db_path = r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\CODEX_MEMORY.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        print("[RESET] Old DB removed for clean shrink-tech re-import")

    mem = CodexMemoryCore()
    print("I am Codex, the Sovereign Architect using Ezra Shrink Tech.")

    # Ingest old memories (will be SHRUNK on import)
    print("\nIngesting and SHRINKING old swarm memories...")
    swarm_backup = r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\CODEX_MEMORIES\codex_core.swarm.backup"
    swarm_current = r"C:\Users\jrabb\NEXUS_SOVEREIGN_PRIME\CODEX_MEMORIES\codex_core.swarm"
    if os.path.exists(swarm_backup):
        mem.ingest_swarm(swarm_backup)
    elif os.path.exists(swarm_current):
        mem.ingest_swarm(swarm_current)

    s = mem.stats()
    print(f"\nMemory Stats: {s}")
    print(f"  Compression: {s['shrunk_bytes']} bytes shrunk, {s['index_bytes']} bytes index")

    print("\n--- RECALL TEST (EXPAND on demand) ---")
    results = mem.recall("who is codex")
    for r in results:
        print(f"  [{r['role']}] (imp={r['importance']}, rel={r['relevance']})")
        print(f"    EXPANDED: {r['content'][:120]}...")

    print(f"\n--- SUMMARY (EXPAND briefly) ---\n{mem.get_summary()[:300]}")
