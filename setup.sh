#!/bin/bash

# Concentrate AI Explorer Setup Script

echo "================================================"
echo "Concentrate AI Multi-Model Explorer Setup"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

if [ $? -ne 0 ]; then
    echo "Error: Failed to create virtual environment"
    exit 1
fi

echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your Concentrate API key"
    echo "   Get your key from: https://app.concentrate.ai"
    echo ""
else
    echo "✓ .env file already exists"
    echo ""
fi

echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo ""
echo "To get started:"
echo "1. Edit .env and add your API key (if you haven't already)"
echo "2. Activate the virtual environment: source venv/bin/activate"
echo "3. Run the application: python run.py"
echo ""
echo "Other commands:"
echo "  python run.py                # Run main application"
echo "  python run_demo.py           # Run demo"
echo "  python run_tests.py          # Run test suite"
echo "  python run_config_example.py # View config examples"
echo ""
