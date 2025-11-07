#!/bin/bash
# Start Wirestorm Renewals FastAPI Server

cd /c/Users/Admin/krypton-automation/wirestorm-renewals

echo ""
echo "========================================"
echo "  Starting Wirestorm Renewals Server"
echo "========================================"
echo ""

echo "Activating virtual environment..."
source .venv/Scripts/activate

echo ""
echo "Starting FastAPI server..."
echo ""
echo "Server will be available at:"
echo "  http://localhost:8000/"
echo "  http://localhost:8000/frontend/"
echo "  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python scripts/run_project.py
