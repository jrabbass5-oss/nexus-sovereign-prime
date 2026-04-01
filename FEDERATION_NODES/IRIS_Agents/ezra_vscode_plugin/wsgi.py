"""
EZRA WSGI Configuration
Production-ready WSGI application for deploying EZRA backend with Gunicorn, uWSGI, or similar servers
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from server import app, logger

# ============================================================================
# WSGI APPLICATION ENTRY POINT
# ============================================================================

# This is the WSGI application object that production servers will use
application = app
wsgi_app = app


# ============================================================================
# PRODUCTION CONFIGURATION
# ============================================================================

class ProductionConfig:
    """Production environment configuration"""
    
    # Flask settings
    DEBUG = False
    TESTING = False
    PROPAGATE_EXCEPTIONS = False
    
    # Server settings
    HOST = "0.0.0.0"  # Listen on all interfaces
    PORT = 5000
    THREADED = True
    
    # Logging
    LOG_LEVEL = "INFO"
    
    # CORS settings
    CORS_ORIGINS = [
        "http://localhost:*",
        "http://127.0.0.1:*",
        "vscode-webview://*",
        "https://localhost:*"
    ]
    
    # Security headers
    SECURITY_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    }


class DevelopmentConfig:
    """Development environment configuration"""
    
    DEBUG = True
    TESTING = False
    
    HOST = "127.0.0.1"
    PORT = 5000
    THREADED = True
    
    LOG_LEVEL = "DEBUG"


# Configure based on environment
environment = os.getenv("FLASK_ENV", "production")
if environment == "development":
    config = DevelopmentConfig()
else:
    config = ProductionConfig()

# Apply configuration
for key, value in vars(config).items():
    if not key.startswith("_"):
        app.config[key.upper()] = value

logger.info(f"🔧 WSGI Configuration loaded: {environment.upper()}")
logger.info(f"📡 Host: {config.HOST}:{config.PORT}")
logger.info(f"🐛 Debug: {config.DEBUG}")


# ============================================================================
# MIDDLEWARE & HOOKS
# ============================================================================

@app.before_request
def before_request():
    """Execute before each request"""
    logger.debug(f"Request: {request.method} {request.path}")


@app.after_request
def after_request(response):
    """Execute after each request"""
    
    # Add security headers
    for header, value in config.SECURITY_HEADERS.items():
        response.headers[header] = value
    
    # Add CORS headers
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS, PUT, DELETE"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    
    logger.debug(f"Response: {response.status_code}")
    return response


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(400)
def bad_request(error):
    """Handle 400 Bad Request"""
    logger.warning(f"Bad Request: {error}")
    return {
        "error": "Bad Request",
        "message": str(error),
        "status": 400
    }, 400


@app.errorhandler(404)
def not_found(error):
    """Handle 404 Not Found"""
    logger.warning(f"Not Found: {request.path}")
    return {
        "error": "Not Found",
        "message": f"Endpoint {request.path} not found",
        "status": 404
    }, 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 Server Error"""
    logger.error(f"Server Error: {error}")
    return {
        "error": "Internal Server Error",
        "message": "An unexpected error occurred",
        "status": 500
    }, 500


# ============================================================================
# APPLICATION FACTORY PATTERN
# ============================================================================

def create_app():
    """Application factory for creating configured Flask app"""
    return app


# ============================================================================
# GUNICORN CONFIGURATION
# ============================================================================

class GunicornConfig:
    """Gunicorn WSGI server configuration"""
    
    # Server socket
    bind = "0.0.0.0:5000"
    backlog = 2048
    
    # Worker processes
    workers = 4  # 2-4 x CPU cores
    worker_class = "sync"  # Can be 'gevent', 'eventlet', 'tornado', etc.
    worker_connections = 1000
    timeout = 30
    keepalive = 2
    
    # Logging
    accesslog = "-"  # Log to stdout
    errorlog = "-"   # Log to stderr
    loglevel = "info"
    access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'
    
    # Process naming
    proc_name = "ezra-wsgi"
    
    # SSL (if needed)
    # keyfile = "/path/to/keyfile"
    # certfile = "/path/to/certfile"
    # ca_certs = "/path/to/ca_certs"
    # ssl_version = ssl.PROTOCOL_TLSv1_2
    
    # Server mechanics
    daemon = False
    pidfile = None
    umask = 0
    user = None
    group = None
    tmp_upload_dir = None
    
    # SSL/TLS settings
    # ciphers = "HIGH:!aNULL:!eNULL:!EXPORT:!DES:!RC4:!MD5:!PSK:!SRP:!CAMELLIA"
    
    # Application config
    raw_env = []


# ============================================================================
# DEPLOYMENT INSTRUCTIONS
# ============================================================================

DEPLOYMENT_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║                    EZRA WSGI DEPLOYMENT GUIDE                             ║
╚════════════════════════════════════════════════════════════════════════════╝

OPTION 1: GUNICORN (RECOMMENDED)
─────────────────────────────────

1. Install Gunicorn:
   pip install gunicorn

2. Run with default configuration:
   gunicorn wsgi:application

3. Run with custom configuration:
   gunicorn -c wsgi.py:GunicornConfig wsgi:application

4. Run with specific workers and bind:
   gunicorn -w 4 -b 0.0.0.0:5000 wsgi:application

5. Run with Systemd service:
   Create /etc/systemd/system/ezra-backend.service:
   
   [Unit]
   Description=EZRA Backend Server
   After=network.target
   
   [Service]
   Type=notify
   User=www-data
   Group=www-data
   WorkingDirectory=/opt/ezra
   ExecStart=/usr/local/bin/gunicorn -w 4 -b 127.0.0.1:5000 wsgi:application
   ExecReload=/bin/kill -s HUP \$MAINPID
   KillMode=mixed
   KillSignal=SIGTERM
   Restart=on-failure
   
   [Install]
   WantedBy=multi-user.target
   
   Then run:
   systemctl enable ezra-backend
   systemctl start ezra-backend


OPTION 2: uWSGI
───────────────

1. Install uWSGI:
   pip install uwsgi

2. Run with basic configuration:
   uwsgi --http :5000 --wsgi-file wsgi.py --callable application

3. Run with configuration file (uwsgi.ini):
   [uwsgi]
   http = :5000
   wsgi-file = wsgi.py
   callable = application
   processes = 4
   threads = 2
   master = true
   vacuum = true
   die-on-term = true
   
   Then run:
   uwsgi uwsgi.ini


OPTION 3: NGINX REVERSE PROXY + GUNICORN
──────────────────────────────────────────

1. Install and configure Nginx:
   sudo apt-get install nginx

2. Create /etc/nginx/sites-available/ezra:
   
   upstream ezra_backend {
       server 127.0.0.1:5000;
       keepalive 32;
   }
   
   server {
       listen 80;
       server_name your-domain.com;
       
       client_max_body_size 20M;
       
       location / {
           proxy_pass http://ezra_backend;
           proxy_http_version 1.1;
           proxy_set_header Upgrade \$http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host \$host;
           proxy_set_header X-Real-IP \$remote_addr;
           proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto \$scheme;
           proxy_cache_bypass \$http_upgrade;
       }
   }

3. Enable the site:
   sudo ln -s /etc/nginx/sites-available/ezra /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx

4. Run Gunicorn in background:
   gunicorn -w 4 -b 127.0.0.1:5000 --log-file - wsgi:application &


OPTION 4: DOCKER CONTAINER
────────────────────────────

1. Create Dockerfile:
   
   FROM python:3.11-slim
   
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY . .
   
   EXPOSE 5000
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "wsgi:application"]

2. Create docker-compose.yml:
   
   version: '3.8'
   services:
     ezra-backend:
       build: .
       ports:
         - "5000:5000"
       environment:
         FLASK_ENV: production
       restart: unless-stopped

3. Run with Docker Compose:
   docker-compose up -d


ENVIRONMENT VARIABLES
────────────────────

FLASK_ENV=production          # Set deployment environment
FLASK_DEBUG=0                 # Disable debug mode
GUNICORN_WORKERS=4            # Number of worker processes
GUNICORN_BIND=0.0.0.0:5000    # Bind address and port
LOG_LEVEL=INFO                # Logging level

Example:
   FLASK_ENV=production GUNICORN_WORKERS=8 gunicorn wsgi:application


MONITORING & LOGGING
────────────────────

1. Monitor with systemctl:
   systemctl status ezra-backend
   journalctl -u ezra-backend -f

2. Monitor resource usage:
   top -p $(pgrep -f gunicorn)

3. View logs:
   tail -f /var/log/ezra/access.log
   tail -f /var/log/ezra/error.log

4. Health check endpoint:
   curl http://localhost:5000/api/health


PERFORMANCE TUNING
──────────────────

1. Worker processes: 2-4 x CPU cores
   Example for 4 CPUs: workers = 8-16

2. Worker timeout: 30-60 seconds
   Increase for long-running requests

3. Connection pooling: Enable keepalive

4. Caching: Use Redis for session/cache storage

5. Load balancing: Use multiple Gunicorn instances


SECURITY CHECKLIST
──────────────────

□ HTTPS/SSL enabled
□ Security headers configured
□ CORS properly restricted
□ Rate limiting implemented
□ Input validation enabled
□ Error messages sanitized
□ Dependencies updated
□ Secrets managed with environment variables
□ Database credentials secured
□ Regular backups enabled


ROLLBACK PROCEDURE
──────────────────

If deployment fails:

1. Check logs:
   journalctl -u ezra-backend -n 50

2. Restart service:
   systemctl restart ezra-backend

3. Revert to previous version:
   git checkout previous-tag
   systemctl restart ezra-backend

4. Monitor health:
   curl http://localhost:5000/api/health


SCALING STRATEGY
────────────────

Single Server:
   - 1 nginx instance
   - 4-8 Gunicorn workers
   - Handles ~1000 concurrent connections

Multiple Servers:
   - Load balancer (nginx, HAProxy)
   - Multiple backend servers
   - Shared session store (Redis)
   - Shared database

Cloud Deployment:
   - Auto-scaling groups
   - Container orchestration (Kubernetes)
   - CDN for static assets
   - Managed database services
"""

if __name__ == "__main__":
    print(DEPLOYMENT_GUIDE)
    logger.info("WSGI application ready for production deployment")
