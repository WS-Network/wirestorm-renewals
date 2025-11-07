#!/bin/bash
# Stop all Python processes for wirestorm-renewals

echo "Stopping wirestorm-renewals server..."

# Kill processes on port 8000
PORT_PID=$(netstat -ano | grep ':8000' | awk '{print $5}' | head -1)
if [ ! -z "$PORT_PID" ]; then
    echo "Killing process on port 8000 (PID: $PORT_PID)..."
    taskkill //F //PID $PORT_PID 2>/dev/null
fi

# Kill all Python processes in this directory
ps aux | grep 'python.*wirestorm-renewals' | grep -v grep | awk '{print $2}' | xargs -r kill -9 2>/dev/null

# Alternative: kill by pattern
taskkill //F //IM python.exe 2>/dev/null

echo "Server stopped."
echo ""
echo "To restart, run:"
echo "  bash start_server.sh"
