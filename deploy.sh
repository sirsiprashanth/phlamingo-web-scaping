#!/bin/bash

echo "🚀 Maersk API Integration Deployment Script"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Creating .env file from template..."
    cp .env.example .env
    echo "❗ Please edit .env file with your actual Maersk API credentials"
    echo "   Visit https://developer.maersk.com/ to get your credentials"
fi

# Run tests
echo "🧪 Testing API client..."
python client_example.py

# Start the API service
echo "🌐 Starting API service..."
echo "   API will be available at: http://localhost:8000"
echo "   API Documentation: http://localhost:8000/docs"
echo "   Health Check: http://localhost:8000/health"
echo ""
echo "Press Ctrl+C to stop the service"

python api_service.py
