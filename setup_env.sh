#!/bin/bash

# DhanMitra AI - Environment Setup Script for macOS/Linux
# This script creates a virtual environment and installs all dependencies

set -e  # Exit on error

echo "🚀 DhanMitra AI - Setting up environment..."
echo ""

# Check if Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Display Python version
PYTHON_VERSION=$(python3 --version)
echo "✅ Found $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

if [ ! -d "venv" ]; then
    echo "❌ Error: Failed to create virtual environment."
    exit 1
fi

echo "✅ Virtual environment created successfully"
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies from requirements.txt..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ All dependencies installed successfully"
else
    echo "⚠️  Warning: requirements.txt not found. Skipping dependency installation."
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "To activate the environment in the future, run:"
echo "    source venv/bin/activate"
echo ""
echo "To deactivate the environment, run:"
echo "    deactivate"
echo ""

# Verify installation
echo "🔍 Verifying installation..."
python -c "
try:
    import pandas
    import numpy
    import sklearn
    import sentence_transformers
    import torch
    print('✅ Core packages imported successfully')
except ImportError as e:
    print(f'⚠️  Warning: Some packages could not be imported: {e}')
"

echo ""
echo "Ready to start training! Run:"
echo "    python src/train.py"
