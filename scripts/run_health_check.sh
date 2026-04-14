#!/bin/bash

# GPU Server Health Check Launcher Script
# This script starts the mock BMC server and runs the health check

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=========================================="
echo "GPU Server Fleet Health Check Tool"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo "Virtual environment not found. Running setup.sh..."
    cd "$PROJECT_DIR"
    ./setup.sh
fi

# Activate virtual environment
source "$PROJECT_DIR/venv/bin/activate"

# Check if mockup server is already running
if ! curl -s http://localhost:8000/redfish/v1 > /dev/null 2>&1; then
    echo "Starting mock BMC server in background..."
    cd "$PROJECT_DIR/mockup_server/Redfish-Mockup-Server"
    python3 mockup_server.py --mockup public-rackmount1 &
    MOCKUP_PID=$!
    sleep 3
    echo "Mock server started (PID: $MOCKUP_PID)"
    echo ""
    
    # Store PID to kill later
    echo $MOCKUP_PID > "$PROJECT_DIR/.mockup_pid"
else
    echo "Mock BMC server is already running"
    echo ""
fi

# Run the health check
cd "$PROJECT_DIR"
python3 src/fleet_health.py "$@"

# Cleanup - kill mock server if this script started it
if [ -f "$PROJECT_DIR/.mockup_pid" ]; then
    MOCKUP_PID=$(cat "$PROJECT_DIR/.mockup_pid")
    echo ""
    echo "Stopping mock BMC server (PID: $MOCKUP_PID)..."
    kill $MOCKUP_PID 2>/dev/null || true
    rm "$PROJECT_DIR/.mockup_pid"
fi

deactivate