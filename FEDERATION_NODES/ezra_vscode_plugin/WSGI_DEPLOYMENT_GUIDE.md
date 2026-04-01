# EZRA Backend - WSGI Deployment Guide

## Overview

The EZRA backend now has production-ready WSGI (Web Server Gateway Interface) configuration. WSGI is the standard interface for Python web applications and servers, allowing your Flask app to run reliably in production environments.

## Quick Start

### Local Development (Still Use Flask Debug Server)
```bash
cd ezra_vscode_plugin
python server.py
```

### Production Deployment

#### Option 1: Gunicorn (Recommended) - Linux/macOS
```bash
# Install Gunicorn
pip install -r requirements-prod.txt

# Run with default settings
gunicorn wsgi:application

# Run with custom configuration
gunicorn -c gunicorn_config.py wsgi:application

# Run with specific parameters
gunicorn -w 8 -b 0.0.0.0:5000 wsgi:application

# Run in background
gunicorn -w 8 -b 0.0.0.0:5000 --daemon wsgi:application
```

#### Option 2: Gunicorn - Windows
```batch
# Install dependencies
pip install -r requirements-prod.txt

# Run using deployment script
deploy.bat start

# Check status
deploy.bat status

# View logs
deploy.bat logs

# Stop server
deploy.bat stop
```

#### Option 3: Docker (Recommended for Cloud)
```bash
# Build image
docker build -t ezra-backend .

# Run container
docker run -p 5000:5000 ezra-backend

# Run with Docker Compose
docker-compose up -d

# With Nginx reverse proxy
docker-compose --profile with-nginx up -d

# With Redis caching
docker-compose --profile with-redis up -d
```

#### Option 4: Systemd Service (Linux)
```bash
# Copy service file
sudo cp ezra-backend.service /etc/systemd/system/

# Create log directory
sudo mkdir -p /var/log/ezra
sudo chown www-data:www-data /var/log/ezra

# Enable and start service
sudo systemctl enable ezra-backend
sudo systemctl start ezra-backend

# Check status
sudo systemctl status ezra-backend

# View logs
sudo journalctl -u ezra-backend -f
```

## Files Created

### Core WSGI Files

1. **wsgi.py** (Main Entry Point)
   - WSGI application object for production servers
   - Configuration classes for production/development
   - Security headers and middleware
   - Error handlers for common HTTP errors
   - ~350 lines

2. **gunicorn_config.py**
   - Gunicorn server configuration
   - Worker process settings
   - Logging configuration
   - Hooks for startup/shutdown events
   - ~100 lines

### Deployment Scripts

3. **deploy.sh** (Linux/macOS)
   - Automates start/stop/restart operations
   - Virtual environment management
   - Log management
   - Status checking

4. **deploy.bat** (Windows)
   - Windows batch equivalent of deploy.sh
   - Same functionality for Windows users

### Server Configuration

5. **nginx.conf**
   - Reverse proxy configuration for Nginx
   - SSL/TLS setup
   - Security headers
   - Load balancing configuration
   - Gzip compression

6. **ezra-backend.service** (Systemd)
   - Linux service file for systemd
   - Auto-restart on failure
   - Security hardening
   - Log rotation

### Container Deployment

7. **Dockerfile**
   - Multi-stage Docker image
   - Python 3.11 slim base
   - Health checks
   - Non-root user for security
   - Resource optimization

8. **docker-compose.yml**
   - Complete stack with multiple services
   - Optional Nginx reverse proxy
   - Optional Redis caching
   - Network configuration
   - Volume management

### Dependencies

9. **requirements-prod.txt**
   - Production dependencies only
   - Gunicorn, gevent, security packages
   - ~25 packages listed

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    VS Code Extension                             │
│                    (Webview Client)                              │
└────────────────────┬────────────────────────────────────────────┘
                     │ HTTP/JSON
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Nginx Reverse Proxy                            │
│                  (Optional - Production)                         │
└────────────────────┬────────────────────────────────────────────┘
                     │
        ┌────────────┴─────────────┐
        ▼                          ▼
   ┌─────────┐              ┌─────────┐
   │Gunicorn │              │Gunicorn │
   │ Worker1 │              │ Worker2 │
   │Port 5000│              │Port 5001│
   └────┬────┘              └────┬────┘
        │                        │
        └────────────┬───────────┘
                     ▼
        ┌────────────────────────┐
        │  WSGI Application      │
        │  (wsgi:application)    │
        │  ├─ Flask App          │
        │  ├─ Routing            │
        │  ├─ EZRA Logic         │
        │  └─ Database Logic     │
        └────────────┬───────────┘
                     ▼
        ┌────────────────────────┐
        │  Optional Services     │
        │  ├─ Redis Cache        │
        │  ├─ PostgreSQL DB      │
        │  └─ File Storage       │
        └────────────────────────┘
```

## Configuration

### Environment Variables

```bash
# Flask
FLASK_ENV=production              # production or development
FLASK_DEBUG=0                     # 0 = disabled, 1 = enabled

# Gunicorn
GUNICORN_WORKERS=4                # Number of worker processes
GUNICORN_BIND=0.0.0.0:5000        # Bind address and port
GUNICORN_TIMEOUT=30               # Worker timeout in seconds
GUNICORN_WORKER_CLASS=sync        # Worker class type

# Logging
LOG_LEVEL=INFO                    # DEBUG, INFO, WARNING, ERROR, CRITICAL
GUNICORN_ACCESS_LOG=-             # - = stdout, or file path
GUNICORN_ERROR_LOG=-              # - = stderr, or file path
```

### Performance Tuning

**Worker Count Formula:**
```
Workers = (2 × CPU_Cores) + 1
```

Example:
- 2 CPU cores: 5 workers
- 4 CPU cores: 9 workers
- 8 CPU cores: 17 workers

**Memory Estimate:**
- Each worker: ~50-100 MB
- 4 workers: ~200-400 MB
- 8 workers: ~400-800 MB

## Monitoring

### Health Check Endpoint
```bash
# Direct
curl http://localhost:5000/api/health

# Through Nginx
curl https://your-domain.com/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-26T10:30:00Z"
}
```

### View Logs

#### Docker
```bash
docker logs -f ezra-backend
```

#### Systemd
```bash
sudo journalctl -u ezra-backend -f
```

#### File-based
```bash
tail -f logs/access.log
tail -f logs/error.log
```

## Scaling

### Single Server
- 1 Nginx instance
- 4-8 Gunicorn workers
- ~1000 concurrent connections

### Multiple Servers
```
┌──────────────┐
│Load Balancer │
│ (HAProxy)    │
└──────┬───────┘
       │
   ┌───┴───┐
   ▼       ▼
┌────┐ ┌────┐
│ S1 │ │ S2 │  Backend Servers
└─┬──┘ └──┬─┘
  │       │
  └───┬───┘
      ▼
  ┌────────┐
  │ Redis  │  Shared Cache
  │(Cluster)│
  └───────┘
```

### Kubernetes
```yaml
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ezra-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ezra-backend
  template:
    metadata:
      labels:
        app: ezra-backend
    spec:
      containers:
      - name: ezra
        image: ezra-backend:latest
        ports:
        - containerPort: 5000
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /api/health
            port: 5000
          initialDelaySeconds: 10
          periodSeconds: 10
```

## Troubleshooting

### Server Won't Start
1. Check port availability: `netstat -an | grep 5000`
2. Check logs: `tail -f logs/error.log`
3. Verify Python version: `python --version` (requires 3.8+)
4. Check dependencies: `pip list | grep -i flask`

### High Memory Usage
1. Reduce worker count
2. Enable memory profiling
3. Check for memory leaks in EZRA logic
4. Use Redis for caching instead of in-memory storage

### Slow Response Times
1. Increase worker count
2. Enable Nginx caching
3. Add Redis for session caching
4. Profile EZRA response generation

### Connection Refused
1. Check firewall rules
2. Verify Nginx is proxying correctly
3. Check Gunicorn is listening: `netstat -an | grep 5000`
4. Review Nginx error logs: `/var/log/nginx/error.log`

## Security Checklist

- [ ] HTTPS/SSL enabled
- [ ] Security headers configured
- [ ] CORS properly restricted
- [ ] Rate limiting implemented
- [ ] Input validation enabled
- [ ] Error messages sanitized
- [ ] Dependencies updated
- [ ] Secrets in environment variables
- [ ] Database credentials secured
- [ ] Regular backups enabled
- [ ] Non-root user for service
- [ ] File permissions restricted
- [ ] Firewall rules configured

## Deployment Checklist

- [ ] Install production dependencies
- [ ] Configure environment variables
- [ ] Set FLASK_ENV=production
- [ ] Configure Gunicorn workers
- [ ] Set up Nginx reverse proxy
- [ ] Configure SSL certificates
- [ ] Create log directories
- [ ] Set up log rotation
- [ ] Configure monitoring
- [ ] Test health endpoint
- [ ] Enable systemd service
- [ ] Test restart behavior
- [ ] Document deployment
- [ ] Create rollback plan

## Next Steps

1. **Choose deployment method** - Gunicorn, Docker, or Cloud Platform
2. **Install dependencies** - `pip install -r requirements-prod.txt`
3. **Configure environment** - Set FLASK_ENV and worker count
4. **Set up reverse proxy** - Configure Nginx if needed
5. **Enable monitoring** - Add health checks and logging
6. **Test deployment** - Verify all endpoints working
7. **Document changes** - Update team documentation
8. **Plan rollback** - Document how to revert if issues occur

## References

- [WSGI Specification](https://www.python.org/dev/peps/pep-3333/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Flask Deployment](https://flask.palletsprojects.com/en/2.3.x/deployment/)
- [Nginx Configuration](http://nginx.org/en/docs/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)

