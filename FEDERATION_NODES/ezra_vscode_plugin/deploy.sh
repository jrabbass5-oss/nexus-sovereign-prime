#!/bin/bash
# EZRA Backend - Gunicorn Deployment Script (Linux/macOS)
# Usage: ./deploy.sh [start|stop|restart|status|logs]

set -e

# Configuration
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"
WORKERS=4
PORT=5000
BIND="0.0.0.0:$PORT"
LOGDIR="$PROJECT_DIR/logs"
PIDFILE="$LOGDIR/gunicorn.pid"

# Create logs directory
mkdir -p "$LOGDIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Functions
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_venv() {
    if [ ! -d "$VENV_DIR" ]; then
        print_error "Virtual environment not found at $VENV_DIR"
        print_info "Creating virtual environment..."
        python3 -m venv "$VENV_DIR"
        print_info "Installing dependencies..."
        "$VENV_DIR/bin/pip" install -r "$PROJECT_DIR/requirements-prod.txt"
    fi
}

start_server() {
    print_info "Starting EZRA Backend..."
    check_venv
    
    # Activate virtual environment and start Gunicorn
    source "$VENV_DIR/bin/activate"
    
    cd "$PROJECT_DIR"
    
    gunicorn \
        --workers $WORKERS \
        --bind $BIND \
        --config gunicorn_config.py \
        --log-file "$LOGDIR/access.log" \
        --error-logfile "$LOGDIR/error.log" \
        --pidfile "$PIDFILE" \
        --daemon \
        wsgi:application
    
    print_info "✅ Server started on $BIND (PID file: $PIDFILE)"
    print_info "📝 Logs: $LOGDIR/access.log and $LOGDIR/error.log"
}

stop_server() {
    if [ -f "$PIDFILE" ]; then
        PID=$(cat "$PIDFILE")
        print_info "Stopping EZRA Backend (PID: $PID)..."
        kill $PID 2>/dev/null || print_warn "Process already stopped"
        rm -f "$PIDFILE"
        print_info "✅ Server stopped"
    else
        print_warn "No PID file found at $PIDFILE"
    fi
}

restart_server() {
    print_info "Restarting EZRA Backend..."
    stop_server
    sleep 2
    start_server
}

status_server() {
    if [ -f "$PIDFILE" ]; then
        PID=$(cat "$PIDFILE")
        if ps -p $PID > /dev/null; then
            print_info "✅ Server is running (PID: $PID)"
            print_info "📊 Process info:"
            ps aux | grep $PID | grep -v grep
        else
            print_error "Server is NOT running (stale PID: $PID)"
            rm -f "$PIDFILE"
        fi
    else
        print_error "Server is NOT running"
    fi
}

show_logs() {
    if [ -f "$LOGDIR/access.log" ]; then
        print_info "📜 Recent access logs:"
        tail -20 "$LOGDIR/access.log"
    fi
    
    if [ -f "$LOGDIR/error.log" ]; then
        print_info "❌ Recent error logs:"
        tail -20 "$LOGDIR/error.log"
    fi
}

# Main
case "${1:-status}" in
    start)
        start_server
        ;;
    stop)
        stop_server
        ;;
    restart)
        restart_server
        ;;
    status)
        status_server
        ;;
    logs)
        show_logs
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs}"
        exit 1
        ;;
esac
