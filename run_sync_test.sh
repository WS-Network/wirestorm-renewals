#!/bin/bash
# Run sync test with configured credentials

cd /c/Users/Admin/krypton-automation/wirestorm-renewals

echo "Activating virtual environment..."
source .venv/Scripts/activate

echo ""
echo "Running sync test..."
python test_sync_now.py

echo ""
read -p "Press Enter to continue..."
