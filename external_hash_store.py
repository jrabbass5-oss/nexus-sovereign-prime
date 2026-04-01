
"""
External Hash Store for Tamper-Evident Receipt Notarization

This module provides an append-only hash store that maintains tamper-evident
audit trails for receipt signatures. Each receipt hash is stored in an
immutable log that can be used to verify the integrity of the entire chain.
"""

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import time
from datetime import datetime, timezone

# Constants
HASH_STORE_DIR = Path("artifacts/hash_store")
HASH_LOG_FILE = HASH_STORE_DIR / "hash_log.jsonl"
HASH_INDEX_FILE = HASH_STORE_DIR / "hash_index.json"
HASH_STORE_SECRET = os.environ.get("HASH_STORE_SECRET", "change_this_hash_store_secret")

class ExternalHashStore:
    """Append-only hash store for tamper-evident receipt notarization."""

    def __init__(self):
        self.store_dir = HASH_STORE_DIR
        self.log_file = HASH_LOG_FILE
        self.index_file = HASH_INDEX_FILE
        self._ensure_store_exists()
        self._load_index()

    def _ensure_store_exists(self):
        """Create the hash store directory and initialize files if needed."""
        self.store_dir.mkdir(parents=True, exist_ok=True)

        # Initialize log file if it doesn't exist
        if not self.log_file.exists():
            self.log_file.write_text("", encoding="utf-8")

        # Initialize index if it doesn't exist
        if not self.index_file.exists():
            self._save_index({})

    def _load_index(self):
        """Load the hash index from disk."""
        try:
            if self.index_file.exists():
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    self.index = json.load(f)
            else:
                self.index = {}
        except Exception:
            self.index = {}

    def _save_index(self, index: Dict[str, Dict]):
        """Save the hash index to disk."""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)

    def _now_utc(self) -> str:
        """Get current UTC timestamp in ISO format."""
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def _compute_entry_hash(self, entry: Dict) -> str:
        """Compute hash for a log entry to ensure immutability."""
        # Canonicalize the entry for consistent hashing
        canonical = json.dumps(entry, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
        return hashlib.sha256(canonical.encode('utf-8')).hexdigest()

    def store_receipt_hash(self, receipt_ulid: str, receipt_hash: str, receipt_path: str,
                          metadata: Optional[Dict] = None) -> Dict[str, str]:
        """
        Store a receipt hash in the external tamper-evident log.

        Args:
            receipt_ulid: Unique identifier for the receipt
            receipt_hash: The HMAC hash from the receipt signature
            receipt_path: Path to the receipt file
            metadata: Optional additional metadata

        Returns:
            Dict with entry details including external hash and position
        """
        # Get the current log position (line count)
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                position = len(lines)
        except Exception:
            position = 0

        # Create log entry
        entry = {
            "timestamp": self._now_utc(),
            "receipt_ulid": receipt_ulid,
            "receipt_hash": receipt_hash,
            "receipt_path": str(receipt_path),
            "position": position,
            "metadata": metadata or {}
        }

        # Add previous entry's hash for chain integrity (if not first entry)
        if position > 0:
            try:
                prev_entry = json.loads(lines[-1])
                entry["prev_entry_hash"] = self._compute_entry_hash(prev_entry)
            except Exception:
                # If we can't read the previous entry, the chain is broken
                entry["chain_broken"] = True

        # Compute this entry's hash
        entry_hash = self._compute_entry_hash(entry)
        entry["entry_hash"] = entry_hash

        # Append to log file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')

        # Update index
        self.index[receipt_ulid] = {
            "receipt_hash": receipt_hash,
            "entry_hash": entry_hash,
            "position": position,
            "timestamp": entry["timestamp"],
            "receipt_path": str(receipt_path)
        }
        self._save_index(self.index)

        return {
            "external_hash": entry_hash,
            "position": position,
            "stored_at": entry["timestamp"]
        }

    def verify_receipt_hash(self, receipt_ulid: str, receipt_hash: str) -> Dict[str, any]:
        """
        Verify a receipt hash against the external store.

        Args:
            receipt_ulid: The receipt ULID to verify
            receipt_hash: The hash to verify

        Returns:
            Dict with verification results
        """
        if receipt_ulid not in self.index:
            return {
                "verified": False,
                "error": "receipt_not_found_in_store",
                "receipt_ulid": receipt_ulid
            }

        stored_info = self.index[receipt_ulid]
        stored_hash = stored_info["receipt_hash"]

        if stored_hash != receipt_hash:
            return {
                "verified": False,
                "error": "hash_mismatch",
                "stored_hash": stored_hash,
                "provided_hash": receipt_hash,
                "receipt_ulid": receipt_ulid
            }

        return {
            "verified": True,
            "receipt_ulid": receipt_ulid,
            "stored_hash": stored_hash,
            "position": stored_info["position"],
            "timestamp": stored_info["timestamp"]
        }

    def verify_chain_integrity(self) -> Dict[str, any]:
        """
        Verify the integrity of the entire hash log chain.

        Returns:
            Dict with chain verification results
        """
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            if not lines:
                return {"chain_valid": True, "entries": 0, "errors": []}

            errors = []
            prev_entry_hash = None

            for i, line in enumerate(lines):
                try:
                    entry = json.loads(line.strip())

                    # Verify entry hash
                    computed_hash = self._compute_entry_hash(entry)
                    if computed_hash != entry.get("entry_hash"):
                        errors.append(f"entry_{i}_hash_mismatch")

                    # Verify chain linkage
                    if i > 0:
                        if entry.get("prev_entry_hash") != prev_entry_hash:
                            errors.append(f"entry_{i}_chain_broken")
                        if entry.get("chain_broken"):
                            errors.append(f"entry_{i}_marked_broken")

                    prev_entry_hash = computed_hash

                except Exception as e:
                    errors.append(f"entry_{i}_parse_error: {str(e)}")

            return {
                "chain_valid": len(errors) == 0,
                "entries": len(lines),
                "errors": errors
            }

        except Exception as e:
            return {
                "chain_valid": False,
                "entries": 0,
                "errors": [f"log_read_error: {str(e)}"]
            }

    def get_receipt_history(self, limit: int = 50) -> List[Dict]:
        """
        Get recent receipt history from the hash store.

        Args:
            limit: Maximum number of entries to return

        Returns:
            List of recent hash store entries
        """
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            entries = []
            for line in reversed(lines[-limit:]):
                try:
                    entry = json.loads(line.strip())
                    entries.append(entry)
                except Exception:
                    continue

            return entries

        except Exception:
            return []

# Global instance
hash_store = ExternalHashStore()

def store_receipt_hash(receipt_ulid: str, receipt_hash: str, receipt_path: str,
                      metadata: Optional[Dict] = None) -> Dict[str, str]:
    """
    Convenience function to store a receipt hash in the external store.
    """
    return hash_store.store_receipt_hash(receipt_ulid, receipt_hash, receipt_path, metadata)

def verify_receipt_hash(receipt_ulid: str, receipt_hash: str) -> Dict[str, any]:
    """
    Convenience function to verify a receipt hash against the external store.
    """
    return hash_store.verify_receipt_hash(receipt_ulid, receipt_hash)

def verify_hash_chain_integrity() -> Dict[str, any]:
    """
    Convenience function to verify the entire hash chain integrity.
    """
    return hash_store.verify_chain_integrity()

def get_receipt_history(limit: int = 50) -> List[Dict]:
    """
    Convenience function to get recent receipt history.
    """
    return hash_store.get_receipt_history(limit)
