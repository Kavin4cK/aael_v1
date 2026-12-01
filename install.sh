#!/bin/bash

set -e

echo "======================================"
echo "   AgriIntellect - Initial Setup"
echo "======================================"

# Update package lists
sudo apt update

# Install required system packages
sudo apt install -y \
    python3-venv \
    python3-pip \
    python3-pygame \
    python3-serial

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    python3 -m venv --system-site-packages .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Give the current user serial-port permissions
sudo usermod -aG dialout "$USER"

echo ""
echo "======================================"
echo "   Setup completed successfully!"
echo "======================================"
echo "Please reboot or log out and log back in"
echo "once to apply serial-port permissions."
echo ""
echo "After that, run: ./run.sh"