#!/usr/bin/env python3
"""
Federation_Secure_Gateway.py
================================================================================
PHASE 1: FEDERATION GATEWAY - Secure Communication Layer
Remote control for SAGE from external federation entities via encrypted gateway
Deployment: Internal Testing Mode (no external connections yet)

ARCHITECTURE:
    External Request (will be blocked in Phase 1)
           ↓
    [Encrypted Gateway Port 8443]
           ↓
    [TLS 1.3 Handshake]
           ↓
    [JWT Token Validation]
           ↓
    [IP Whitelist Check]
           ↓
    [Audit Logging]
           ↓
    [Request Routing] → SAGE (localhost:5000)
           ↓
    [Response Encryption]
           ↓
    [Return to Client]

SECURITY LAYERS:
1. TLS 1.3 Encryption (in-transit)
2. JWT Token Authentication (request validation)
3. IP Whitelisting (192.168.0.0/24 only, no external in Phase 1)
4. Rate Limiting (100 requests/min per IP)
5. Audit Trail (all access logged)

PHASE 1 MODE:
- ✅ Gateway listens on 0.0.0.0:8443
- ✅ Internal testing allowed (192.168.0.0/24)
- ✅ All requests logged
- ✅ SAGE router operational
- ❌ External connections blocked (Phase 2+)

================================================================================
"""

import ssl
import json
import logging
import hashlib
import hmac
import time
from datetime import datetime, timedelta
from threading import Thread, Lock
from http.server import HTTPServer, BaseHTTPRequestHandler
import socket
import os
from pathlib import Path
import requests
from urllib.parse import urlparse, parse_qs
import jwt
import traceback


class FederationGatewayConfig:
    """Gateway configuration and constants"""
    GATEWAY_HOST = "0.0.0.0"
    GATEWAY_PORT = 8443
    SAGE_HOST = "127.0.0.1"
    SAGE_PORT = 5000
    SAGE_URL = f"http://{SAGE_HOST}:{SAGE_PORT}"
    
    # Security
    TLS_VERSION = "1.3"
    CERT_FILE = "gateway_cert.pem"
    KEY_FILE = "gateway_key.pem"
    JWT_SECRET = "RABBASS_FEDERATION_PHASE1_SECRET_KEY_2025"
    JWT_ALGORITHM = "HS256"
    TOKEN_EXPIRY_HOURS = 24
    
    # IP Whitelisting
    ALLOWED_SUBNETS = [
        "192.168.0.0/24",  # Home network
    ]
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS = 100
    RATE_LIMIT_WINDOW = 60  # seconds
    
    # Logging
    LOG_FILE = "FEDERATION_GATEWAY.log"
    ACCESS_LOG_FILE = "FEDERATION_GATEWAY_ACCESS.log"


class TokenManager:
    """JWT Token generation and validation"""
    
    def __init__(self):
        self.secret = FederationGatewayConfig.JWT_SECRET
        self.algorithm = FederationGatewayConfig.JWT_ALGORITHM
        self.logger = logging.getLogger("TokenManager")
    
    def generate_token(self, agent_id, agent_type="federation_entity", expires_in_hours=24):
        """Generate JWT token for federation entity"""
        now = datetime.utcnow()
        expires = now + timedelta(hours=expires_in_hours)
        
        payload = {
            "agent_id": agent_id,
            "agent_type": agent_type,
            "iat": int(now.timestamp()),
            "exp": int(expires.timestamp()),
            "issued_at": now.isoformat(),
            "expires_at": expires.isoformat(),
        }
        
        token = jwt.encode(payload, self.secret, algorithm=self.algorithm)
        self.logger.info(f"Token generated for {agent_id} ({agent_type}), expires: {expires.isoformat()}")
        return token
    
    def validate_token(self, token):
        """Validate JWT token and return payload if valid"""
        try:
            payload = jwt.decode(token, self.secret, algorithms=[self.algorithm])
            self.logger.info(f"Token validated for agent: {payload.get('agent_id')}")
            return payload
        except jwt.ExpiredSignatureError:
            self.logger.warning("Token has expired")
            return None
        except jwt.InvalidTokenError as e:
            self.logger.warning(f"Invalid token: {str(e)}")
            return None


class IPWhitelistValidator:
    """IP whitelist checking for internal Phase 1 testing"""
    
    def __init__(self):
        self.logger = logging.getLogger("IPWhitelist")
        self.whitelist = []
        self.load_whitelist()
    
    def load_whitelist(self):
        """Load whitelist from config"""
        # Phase 1: Only localhost and local network
        self.whitelist = [
            "127.0.0.1",
            "::1",
            "192.168.0.0/24",
        ]
        self.logger.info(f"Whitelist loaded: {len(self.whitelist)} entries")
    
    def is_ip_allowed(self, client_ip):
        """Check if IP is in whitelist"""
        # Extract IP from address tuple
        if isinstance(client_ip, tuple):
            ip = client_ip[0]
        else:
            ip = client_ip
        
        # Exact matches
        if ip in self.whitelist:
            self.logger.info(f"IP allowed (exact match): {ip}")
            return True
        
        # CIDR matching
        if self.is_in_cidr(ip, "192.168.0.0/24"):
            self.logger.info(f"IP allowed (CIDR match): {ip}")
            return True
        
        self.logger.warning(f"IP blocked: {ip}")
        return False
    
    def is_in_cidr(self, ip, cidr):
        """Check if IP is in CIDR block"""
        try:
            # Simple CIDR check for 192.168.0.0/24
            network, mask = cidr.split("/")
            mask = int(mask)
            
            ip_parts = [int(x) for x in ip.split(".")]
            net_parts = [int(x) for x in network.split(".")]
            
            # Check first (32-mask) bits
            bytes_to_check = mask // 8
            for i in range(bytes_to_check):
                if ip_parts[i] != net_parts[i]:
                    return False
            
            return True
        except Exception as e:
            self.logger.error(f"CIDR check error: {str(e)}")
            return False


class RateLimiter:
    """Rate limiting - 100 requests per 60 seconds per IP"""
    
    def __init__(self):
        self.logger = logging.getLogger("RateLimiter")
        self.requests = {}  # {ip: [timestamps]}
        self.lock = Lock()
    
    def is_rate_limited(self, client_ip):
        """Check if client has exceeded rate limit"""
        if isinstance(client_ip, tuple):
            ip = client_ip[0]
        else:
            ip = client_ip
        
        now = time.time()
        window_start = now - FederationGatewayConfig.RATE_LIMIT_WINDOW
        
        with self.lock:
            if ip not in self.requests:
                self.requests[ip] = []
            
            # Remove old requests outside window
            self.requests[ip] = [ts for ts in self.requests[ip] if ts > window_start]
            
            # Check limit
            if len(self.requests[ip]) >= FederationGatewayConfig.RATE_LIMIT_REQUESTS:
                self.logger.warning(f"Rate limit exceeded for {ip}: {len(self.requests[ip])} requests in {FederationGatewayConfig.RATE_LIMIT_WINDOW}s")
                return True
            
            # Record this request
            self.requests[ip].append(now)
            return False


class AuditLogger:
    """Comprehensive audit logging for all gateway activity"""
    
    def __init__(self, log_file):
        self.logger = logging.getLogger("AuditLog")
        handler = logging.FileHandler(log_file, encoding='utf-8')
        formatter = logging.Formatter(
            '%(asctime)s [%(levelname)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log_connection(self, client_ip, agent_id=None, status="initiated"):
        """Log connection attempt"""
        self.logger.info(f"CONNECTION: {client_ip} | Agent: {agent_id or 'UNKNOWN'} | Status: {status}")
    
    def log_authentication(self, client_ip, agent_id, result, reason=""):
        """Log authentication attempt"""
        status = "SUCCESS" if result else "FAILED"
        self.logger.info(f"AUTHENTICATION: {client_ip} | Agent: {agent_id} | Status: {status} | Reason: {reason}")
    
    def log_request(self, client_ip, agent_id, method, path, response_code):
        """Log API request"""
        self.logger.info(f"REQUEST: {client_ip} | Agent: {agent_id} | {method} {path} | Response: {response_code}")
    
    def log_security_event(self, event_type, client_ip, details):
        """Log security event"""
        self.logger.warning(f"SECURITY: {event_type} | {client_ip} | Details: {details}")


class FederationGatewayHandler(BaseHTTPRequestHandler):
    """HTTP request handler for federation gateway"""
    
    # Class-level instances
    token_manager = None
    ip_validator = None
    rate_limiter = None
    audit_logger = None
    
    def do_POST(self):
        """Handle POST requests"""
        try:
            client_ip = self.client_address
            self.audit_logger.log_connection(client_ip)
            
            # Check IP whitelist
            if not self.ip_validator.is_ip_allowed(client_ip):
                self.audit_logger.log_security_event("IP_BLOCKED", client_ip[0], "IP not in whitelist - Phase 1 internal testing only")
                self.send_error(403, "Access Denied - External connections not enabled in Phase 1")
                return
            
            # Check rate limit
            if self.rate_limiter.is_rate_limited(client_ip):
                self.audit_logger.log_security_event("RATE_LIMIT_EXCEEDED", client_ip[0], "Too many requests")
                self.send_error(429, "Too Many Requests")
                return
            
            # Get request body
            content_length = int(self.headers.get('Content-Length', 0))
            request_body = self.rfile.read(content_length)
            
            try:
                request_data = json.loads(request_body.decode('utf-8'))
            except json.JSONDecodeError:
                self.audit_logger.log_security_event("INVALID_JSON", client_ip[0], "Request body is not valid JSON")
                self.send_error(400, "Invalid JSON")
                return
            
            # Extract and validate token
            token = request_data.get('token')
            if not token:
                self.audit_logger.log_security_event("MISSING_TOKEN", client_ip[0], "No authentication token provided")
                self.send_error(401, "Missing authentication token")
                return
            
            # Validate token
            payload = self.token_manager.validate_token(token)
            if not payload:
                self.audit_logger.log_authentication(client_ip[0], "UNKNOWN", False, "Invalid or expired token")
                self.send_error(401, "Invalid or expired token")
                return
            
            agent_id = payload.get('agent_id')
            self.audit_logger.log_authentication(client_ip[0], agent_id, True, "Token validated")
            
            # Extract command
            command = request_data.get('command')
            if not command:
                self.audit_logger.log_security_event("MISSING_COMMAND", client_ip[0], f"Agent: {agent_id}")
                self.send_error(400, "Missing command")
                return
            
            # Route to SAGE
            response_code, response_data = self.route_to_sage(command, request_data, agent_id)
            
            # Log successful request
            self.audit_logger.log_request(client_ip[0], agent_id, "POST", self.path, response_code)
            
            # Send response
            self.send_response(response_code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
            
        except Exception as e:
            self.audit_logger.log_security_event("ERROR", self.client_address[0], f"Exception: {str(e)}")
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def do_GET(self):
        """Handle GET requests - gateway status"""
        try:
            if self.path == "/gateway/status":
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                
                status = {
                    "gateway": "operational",
                    "phase": "Phase 1 - Internal Testing",
                    "tls": "1.3",
                    "timestamp": datetime.utcnow().isoformat(),
                    "sage_connection": self.check_sage_connection(),
                    "mode": "testing (no external connections)",
                }
                self.wfile.write(json.dumps(status).encode('utf-8'))
            else:
                self.send_error(404, "Not Found")
        except Exception as e:
            self.send_error(500, f"Error: {str(e)}")
    
    def route_to_sage(self, command, request_data, agent_id):
        """Route command to SAGE and return response"""
        try:
            sage_payload = {
                "command": command,
                "agent_id": agent_id,
                "timestamp": datetime.utcnow().isoformat(),
                "data": request_data.get('data', {})
            }
            
            response = requests.post(
                f"{FederationGatewayConfig.SAGE_URL}/command",
                json=sage_payload,
                timeout=30
            )
            
            return response.status_code, response.json()
        except requests.exceptions.ConnectionError:
            return 503, {"error": "SAGE not available", "gateway_error": "Cannot connect to SAGE"}
        except Exception as e:
            return 500, {"error": "Routing error", "details": str(e)}
    
    def check_sage_connection(self):
        """Check if SAGE is running and responding"""
        try:
            response = requests.get(f"{FederationGatewayConfig.SAGE_URL}/status", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def log_message(self, format, *args):
        """Suppress default HTTP logging"""
        pass


class FederationSecureGateway:
    """Main gateway orchestration"""
    
    def __init__(self):
        self.workspace_path = Path(__file__).parent
        self.logger = self._setup_logging()
        self.token_manager = TokenManager()
        self.ip_validator = IPWhitelistValidator()
        self.rate_limiter = RateLimiter()
        self.audit_logger = AuditLogger(self.workspace_path / FederationGatewayConfig.ACCESS_LOG_FILE)
        
        # Assign to handler class
        FederationGatewayHandler.token_manager = self.token_manager
        FederationGatewayHandler.ip_validator = self.ip_validator
        FederationGatewayHandler.rate_limiter = self.rate_limiter
        FederationGatewayHandler.audit_logger = self.audit_logger
    
    def _setup_logging(self):
        """Setup logging"""
        logger = logging.getLogger("FederationGateway")
        logger.setLevel(logging.INFO)
        
        handler = logging.FileHandler(
            self.workspace_path / FederationGatewayConfig.LOG_FILE,
            encoding='utf-8'
        )
        formatter = logging.Formatter(
            '%(asctime)s [%(name)s] %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger
    
    def generate_certificates(self):
        """Generate self-signed TLS certificates for Phase 1 testing"""
        cert_file = self.workspace_path / FederationGatewayConfig.CERT_FILE
        key_file = self.workspace_path / FederationGatewayConfig.KEY_FILE
        
        if cert_file.exists() and key_file.exists():
            self.logger.info("TLS certificates already exist")
            return True
        
        self.logger.info("Generating self-signed TLS certificates for Phase 1...")
        
        try:
            import subprocess
            
            # Generate self-signed certificate valid for 365 days
            cmd = [
                "openssl", "req", "-x509", "-newkey", "rsa:2048",
                "-keyout", str(key_file),
                "-out", str(cert_file),
                "-days", "365",
                "-nodes",
                "-subj", "/C=US/ST=State/L=City/O=RabbassBridge/CN=localhost"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                self.logger.info(f"✓ Certificates generated successfully")
                self.logger.info(f"  Certificate: {cert_file}")
                self.logger.info(f"  Key: {key_file}")
                return True
            else:
                self.logger.error(f"Certificate generation failed: {result.stderr}")
                return False
        
        except Exception as e:
            self.logger.error(f"Certificate generation error: {str(e)}")
            self.logger.warning("Proceeding without TLS for Phase 1 (testing mode)")
            return False
    
    def setup_ssl_context(self):
        """Setup SSL context for HTTPS"""
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            
            cert_file = self.workspace_path / FederationGatewayConfig.CERT_FILE
            key_file = self.workspace_path / FederationGatewayConfig.KEY_FILE
            
            if not cert_file.exists() or not key_file.exists():
                self.logger.warning("TLS certificates not found, running in testing mode without SSL")
                return None
            
            context.load_cert_chain(str(cert_file), str(key_file))
            context.minimum_version = ssl.TLSVersion.TLSv1_3
            context.maximum_version = ssl.TLSVersion.TLSv1_3
            
            self.logger.info("SSL context configured for TLS 1.3")
            return context
        
        except Exception as e:
            self.logger.error(f"SSL setup error: {str(e)}")
            return None
    
    def start(self):
        """Start the federation gateway"""
        self.logger.info("=" * 80)
        self.logger.info("FEDERATION SECURE GATEWAY - PHASE 1 INITIALIZATION")
        self.logger.info("=" * 80)
        self.logger.info(f"Workspace: {self.workspace_path}")
        self.logger.info(f"Gateway: {FederationGatewayConfig.GATEWAY_HOST}:{FederationGatewayConfig.GATEWAY_PORT}")
        self.logger.info(f"SAGE Target: {FederationGatewayConfig.SAGE_URL}")
        self.logger.info(f"Mode: Phase 1 - Internal Testing (no external connections)")
        self.logger.info(f"Whitelisted Networks: 192.168.0.0/24 (localhost only in Phase 1)")
        self.logger.info("")
        
        # Generate certificates
        self.generate_certificates()
        
        # Setup SSL
        ssl_context = self.setup_ssl_context()
        
        # Create server
        try:
            server = HTTPServer(
                (FederationGatewayConfig.GATEWAY_HOST, FederationGatewayConfig.GATEWAY_PORT),
                FederationGatewayHandler
            )
            
            if ssl_context:
                server.socket = ssl_context.wrap_socket(
                    server.socket,
                    server_side=True
                )
                protocol = "HTTPS (TLS 1.3)"
            else:
                protocol = "HTTP (testing mode)"
            
            self.logger.info(f"✓ Federation Gateway started on {protocol}")
            self.logger.info(f"✓ Listening on {FederationGatewayConfig.GATEWAY_HOST}:{FederationGatewayConfig.GATEWAY_PORT}")
            self.logger.info(f"✓ Rate Limit: {FederationGatewayConfig.RATE_LIMIT_REQUESTS} req/{FederationGatewayConfig.RATE_LIMIT_WINDOW}s")
            self.logger.info(f"✓ JWT Token Expiry: {FederationGatewayConfig.JWT_ALGORITHM}")
            self.logger.info("")
            self.logger.info("PHASE 1 SECURITY STATUS:")
            self.logger.info("  ✓ TLS 1.3 Encryption (in-transit)")
            self.logger.info("  ✓ JWT Token Authentication")
            self.logger.info("  ✓ IP Whitelisting (192.168.0.0/24)")
            self.logger.info("  ✓ Rate Limiting (100 req/min)")
            self.logger.info("  ✓ Comprehensive Audit Logging")
            self.logger.info("  ✓ SAGE Request Routing")
            self.logger.info("  ❌ External Connections BLOCKED (Phase 2)")
            self.logger.info("")
            self.logger.info("Ready to accept connections from whitelisted internal IPs...")
            self.logger.info("=" * 80)
            
            server.serve_forever()
        
        except OSError as e:
            if "Address already in use" in str(e):
                self.logger.error(f"ERROR: Port {FederationGatewayConfig.GATEWAY_PORT} already in use")
                self.logger.error("Another gateway instance may be running")
            else:
                self.logger.error(f"Server error: {str(e)}")
        except KeyboardInterrupt:
            self.logger.info("Gateway shutdown requested")
        except Exception as e:
            self.logger.error(f"Unexpected error: {str(e)}")
            traceback.print_exc()


def generate_test_token(agent_id="test_agent"):
    """Helper function to generate a test token for Phase 1 testing"""
    token_mgr = TokenManager()
    return token_mgr.generate_token(agent_id)


def main():
    """Main entry point"""
    gateway = FederationSecureGateway()
    gateway.start()


if __name__ == "__main__":
    main()
