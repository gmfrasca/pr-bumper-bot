#!/bin/bash
# Setup script for PR Bumper Bot

set -e

echo "Setting up PR Bumper Bot..."

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Found Python $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✓ Setup complete!"
echo ""
echo "To use the bot:"
echo "  1. Activate the virtual environment: source .venv/bin/activate"
echo "  2. Set your GitHub token: export GITHUB_TOKEN='your_token_here'"
echo "  3. Run the bot: python -m bumperbot"
echo ""
echo "See README.md for more information."


