"""
Gunicorn Configuration for EZRA Backend
Reference: http://docs.gunicorn.org/en/stable/settings.html
"""

import multiprocessing
import os

# ============================================================================
# SERVER SOCKET
# ============================================================================

# The socket to bind
bind = os.getenv("GUNICORN_BIND", "0.0.0.0:5000")

# Maximum number of pending connections
backlog = 2048

# ============================================================================
# WORKER PROCESSES
# ============================================================================

# Number of worker processes
# Formula: (2 x CPU_cores) + 1
# For auto-detection:
workers = int(os.getenv("GUNICORN_WORKERS", multiprocessing.cpu_count() * 2 + 1))

# Worker class
# Options: sync (default), eventlet, gevent, tornado, etc.
worker_class = os.getenv("GUNICORN_WORKER_CLASS", "sync")

# Maximum number of requests a worker will process before restarting
max_requests = 1000
max_requests_jitter = 50

# Timeout for worker process
timeout = int(os.getenv("GUNICORN_TIMEOUT", 30))

# Keepalive timeout
keepalive = int(os.getenv("GUNICORN_KEEPALIVE", 2))

# ============================================================================
# LOGGING
# ============================================================================

# Log level
loglevel = os.getenv("LOG_LEVEL", "info")

# Access log
accesslog = os.getenv("GUNICORN_ACCESS_LOG", "-")

# Error log
errorlog = os.getenv("GUNICORN_ERROR_LOG", "-")

# Access log format
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# ============================================================================
# PROCESS NAMING
# ============================================================================

# Process name
proc_name = "ezra-backend"

# ============================================================================
# SERVER MECHANICS
# ============================================================================

# Run as daemon
daemon = False

# PID file
pidfile = None

# Umask
umask = 0

# User/group to run as (Linux/Unix only)
# user = "www-data"
# group = "www-data"

# ============================================================================
# SSL/TLS
# ============================================================================

# Keyfile for SSL
# keyfile = "/path/to/keyfile.pem"

# Certfile for SSL
# certfile = "/path/to/certfile.pem"

# CA certificates
# ca_certs = "/path/to/ca_certs.pem"

# ============================================================================
# HOOKS
# ============================================================================

def on_starting(server):
    """Called when the arbiter starts."""
    print("🚀 EZRA Backend starting...")


def when_ready(server):
    """Called when workers are ready."""
    print(f"✅ EZRA Backend ready with {workers} workers")


def on_exit(server):
    """Called when the arbiter exits."""
    print("🛑 EZRA Backend stopped")
