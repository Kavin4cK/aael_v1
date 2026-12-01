#!/bin/bash

set -e

# Navigate to the directory containing this script
cd "$(dirname "$0")"

echo "======================================"
echo "   Starting AgriIntellect"
echo "======================================"

# Check virtual environment
if [ ! -d ".venv" ]; then
    echo "Virtual environment not found."
    echo "Please execute ./install.sh first."
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Launch application
python main.py