#!/usr/bin/env python3
"""
ETERNAL Federation Manifest System
===================================
Replaces boolean federation toggles with signed-manifest enforcement.

No federation can be enabled without:
- Valid signed manifest
- Multi-signature quorum (minimum 2)
- Authorized scope definition
- Non-expired validity

Owner: Sage (RabbassBridge Security Layer)
Date: 2025-12-11
"""

import json
import base64
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict


# ============================================================================
# FEDERATION MANIFEST DATA STRUCTURES
# ============================================================================

@dataclass
class ManifestScope:
    """Defines what federation action is authorized"""
    allowed_hosts: List[str]  # IP addresses or hostnames
    allowed_domains: List[str]  # Network domains
    max_instances: int  # Maximum replicated instances
    expires_at: str  # ISO8601 timestamp
    allow_cross_network: bool = False
    allow_usb_propagation: bool = False


@dataclass
class ManifestBody:
    """Core manifest content"""
    action: str  # e.g., "federation_release", "swarm_expansion"
    issuer: str  # Who authorized this
    issued_at: str  # ISO8601 timestamp
    scope: Dict  # ManifestScope as dict
    rationale: str = ""  # Why this federation is needed


@dataclass
class ManifestSignature:
    """Individual signature in a manifest"""
    key_id: str  # ID of the signer
    signature: str  # Base64-encoded signature
    signed_at: str  # ISO8601 timestamp


@dataclass
class FederationManifest:
    """Complete signed federation manifest"""
    body: Dict  # ManifestBody as dict
    signatures: List[Dict]  # List of ManifestSignature as dicts
    
    def to_json(self) -> str:
        """Serialize manifest to JSON"""
        return json.dumps(asdict(self), indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'FederationManifest':
        """Deserialize manifest from JSON"""
        data = json.loads(json_str)
        return cls(**data)


# ============================================================================
# MANIFEST VERIFICATION
# ============================================================================

def canonical_serialize_manifest(manifest_body: Dict) -> bytes:
    """Serialize manifest body for signature verification"""
    return json.dumps(
        manifest_body,
        sort_keys=True,
        separators=(",", ":")
    ).encode('utf-8')


def verify_manifest_signature(
    manifest_body: Dict,
    signature_b64: str,
    public_key
) -> bool:
    """Verify a single signature on manifest body"""
    try:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        
        sig = base64.b64decode(signature_b64)
        payload = canonical_serialize_manifest(manifest_body)
        
        public_key.verify(
            sig,
            payload,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False


def verify_federation_manifest(
    manifest: FederationManifest,
    public_key_registry: Dict,
    required_quorum: int = 2
) -> Tuple[bool, Optional[str]]:
    """
    Verify a federation manifest.
    
    Args:
        manifest: FederationManifest object
        public_key_registry: {key_id: public_key_object}
        required_quorum: Minimum valid signatures required
    
    Returns:
        (is_valid: bool, error_msg: str or None)
    """
    
    # Check expiration
    try:
        expires = datetime.fromisoformat(
            manifest.body.get("scope", {}).get("expires_at", "").replace('Z', '+00:00')
        )
        if datetime.utcnow() > expires:
            return False, "Manifest expired"
    except Exception:
        return False, "Invalid expiration timestamp"
    
    # Verify minimum signatures present
    if len(manifest.signatures) < required_quorum:
        return False, f"Not enough signatures: {len(manifest.signatures)} < {required_quorum}"
    
    # Verify each signature
    valid_count = 0
    for sig_obj in manifest.signatures:
        key_id = sig_obj.get("key_id")
        sig_b64 = sig_obj.get("signature")
        
        if not key_id or not sig_b64:
            continue
        
        # Get public key
        pubkey = public_key_registry.get(key_id)
        if not pubkey:
            continue  # Unknown key, skip (but don't fail if quorum met otherwise)
        
        # Verify signature
        if verify_manifest_signature(manifest.body, sig_b64, pubkey):
            valid_count += 1
    
    # Check if quorum met
    if valid_count < required_quorum:
        return False, f"Insufficient valid signatures: {valid_count} < {required_quorum}"
    
    return True, None


# ============================================================================
# FEDERATION ORCHESTRATOR GATE
# ============================================================================

class FederationGate:
    """
    Controls federation activation.
    Replaces boolean toggles with manifest enforcement.
    """
    
    def __init__(self, public_key_registry: Dict, required_quorum: int = 2):
        self.public_key_registry = public_key_registry
        self.required_quorum = required_quorum
        self.active_manifests = []
        self.federation_enabled = False
    
    def can_enable_federation(self, manifest: FederationManifest) -> Tuple[bool, Optional[str]]:
        """Check if federation can be enabled given manifest"""
        return verify_federation_manifest(
            manifest,
            self.public_key_registry,
            self.required_quorum
        )
    
    def enable_federation(self, manifest: FederationManifest) -> Tuple[bool, Optional[str]]:
        """
        Attempt to enable federation with signed manifest.
        Returns (success, error_msg)
        """
        valid, error = self.can_enable_federation(manifest)
        
        if not valid:
            return False, f"Manifest verification failed: {error}"
        
        # Additional scope validation
        scope = manifest.body.get("scope", {})
        
        if not scope.get("allowed_hosts"):
            return False, "Manifest scope missing 'allowed_hosts'"
        
        # Approve federation
        self.active_manifests.append(manifest)
        self.federation_enabled = True
        
        return True, None
    
    def disable_federation(self) -> Tuple[bool, Optional[str]]:
        """Disable federation (requires admin override)"""
        self.active_manifests = []
        self.federation_enabled = False
        return True, None
    
    def is_host_authorized(self, host: str) -> bool:
        """Check if a host is authorized for federation"""
        if not self.federation_enabled:
            return False
        
        for manifest in self.active_manifests:
            scope = manifest.body.get("scope", {})
            allowed_hosts = scope.get("allowed_hosts", [])
            if host in allowed_hosts:
                return True
        
        return False
    
    def get_status(self) -> Dict:
        """Get federation status"""
        return {
            "federation_enabled": self.federation_enabled,
            "active_manifests": len(self.active_manifests),
            "authorized_hosts": self._get_all_authorized_hosts()
        }
    
    def _get_all_authorized_hosts(self) -> List[str]:
        """Get all authorized hosts from active manifests"""
        hosts = set()
        for manifest in self.active_manifests:
            scope = manifest.body.get("scope", {})
            hosts.update(scope.get("allowed_hosts", []))
        return list(hosts)


# ============================================================================
# MANIFEST BUILDERS (for testing & automation)
# ============================================================================

def create_federation_manifest(
    action: str,
    issuer: str,
    allowed_hosts: List[str],
    max_instances: int = 5,
    expires_hours: int = 24,
    rationale: str = ""
) -> FederationManifest:
    """
    Create a federation manifest (before signing).
    
    Args:
        action: Type of federation action
        issuer: Who is requesting this
        allowed_hosts: List of authorized hosts
        max_instances: Maximum replicated instances
        expires_hours: Manifest validity in hours
        rationale: Explanation for audit trail
    
    Returns:
        FederationManifest (unsigned)
    """
    
    expires_at = (datetime.utcnow() + timedelta(hours=expires_hours)).isoformat() + "Z"
    
    body = {
        "action": action,
        "issuer": issuer,
        "issued_at": datetime.utcnow().isoformat() + "Z",
        "scope": {
            "allowed_hosts": allowed_hosts,
            "allowed_domains": [],
            "max_instances": max_instances,
            "expires_at": expires_at,
            "allow_cross_network": False,
            "allow_usb_propagation": False
        },
        "rationale": rationale
    }
    
    return FederationManifest(body=body, signatures=[])


def sign_manifest(
    manifest: FederationManifest,
    private_key,
    key_id: str
) -> FederationManifest:
    """
    Sign a manifest with a private key.
    
    Args:
        manifest: FederationManifest to sign
        private_key: cryptography private key object
        key_id: Identifier for this key
    
    Returns:
        FederationManifest with signature added
    """
    try:
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        
        payload = canonical_serialize_manifest(manifest.body)
        sig_bytes = private_key.sign(
            payload,
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        sig_b64 = base64.b64encode(sig_bytes).decode('utf-8')
        
        sig_obj = {
            "key_id": key_id,
            "signature": sig_b64,
            "signed_at": datetime.utcnow().isoformat() + "Z"
        }
        
        manifest.signatures.append(sig_obj)
        return manifest
    except Exception as e:
        raise Exception(f"Failed to sign manifest: {str(e)}")


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("ETERNAL Federation Manifest System — loaded successfully")
    print("""
    Usage:
        1. Create manifest: manifest = create_federation_manifest(...)
        2. Sign manifest: manifest = sign_manifest(manifest, key, key_id)
        3. Verify: gate.enable_federation(manifest)
    """)
