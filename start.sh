#!/bin/bash
# MamaGuide — Start Script

echo ""
echo "   MamaGuide — Maternal Health Protection System"
echo "=================================================="

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌  Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi

# Check .env
if [ ! -f .env ]; then
    echo "⚠️   No .env file found. Copying from .env.example..."
    cp .env.example .env
    echo "✏️   Please open .env and fill in your API keys, then run this script again."
    exit 1
fi

# Install dependencies if needed
if ! python3 -c "import fastapi" &> /dev/null; then
    echo "📦  Installing dependencies..."
    pip3 install -r requirements.txt
fi

echo ""
echo "✅  Starting server at http://localhost:8000"
echo "   Press Ctrl+C to stop."
echo ""

python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
