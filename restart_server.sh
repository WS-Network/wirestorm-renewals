#!/bin/bash
# Restart wirestorm-renewals server (stop then start)

cd /c/Users/Admin/krypton-automation/wirestorm-renewals

echo "=========================================="
echo "  Restarting Wirestorm Renewals Server"
echo "=========================================="
echo ""

# Stop existing server
echo "Stopping existing server..."
bash stop_server.sh

# Wait a moment
sleep 2

# Start fresh server
echo ""
echo "Starting fresh server..."
bash start_server.sh
