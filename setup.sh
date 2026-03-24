#!/bin/bash

# Lost & Found Reunion - Quick Start Script for Linux/Mac
# This script automates the setup and launch process

echo ""
echo "================================"
echo "Lost & Found Reunion - Quick Start"
echo "================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please visit: https://www.python.org/downloads/"
    exit 1
fi

echo "✓ Python detected"
echo ""

# Step 1: Create virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    echo "Step 1a: Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
    echo "✓ Virtual environment created"
else
    echo "Step 1a: Activating existing virtual environment..."
    source venv/bin/activate
fi
echo ""

# Step 1: Install dependencies
echo "Step 1b: Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"
echo ""

# Step 2: Run the application
echo "Step 2: Starting Lost & Found Reunion..."
echo ""
echo "The application will open at: http://localhost:8501"
echo ""

streamlit run src/app.py
