#!/bin/bash
# NetSentinel setup and launch script for Unix-like systems

set -e

if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed"
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing dependencies..."
pip install -q -r requirements.txt

if [ ! -f ".env" ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
fi

echo "Initializing database..."
python init_db.py

echo "Starting NetSentinel API server..."
python run.py
