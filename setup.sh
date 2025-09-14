#!/bin/bash

# Long Love App Setup Script
# This script sets up the development environment for the Long Love application

set -e  # Exit on any error

echo "🚀 Setting up Long Love - Long Distance Relationship App"
echo "=================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $PYTHON_VERSION is installed, but Python $REQUIRED_VERSION or higher is required."
    exit 1
fi

echo "✅ Python $PYTHON_VERSION detected"

# Create virtual environment
echo "📦 Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install production dependencies
echo "📚 Installing production dependencies..."
pip install -r requirements.txt

# Install development dependencies
echo "🛠️  Installing development dependencies..."
pip install -r requirements-dev.txt

# Create .env file from template
echo "⚙️  Setting up environment configuration..."
if [ ! -f ".env" ]; then
    if [ -f "env.example" ]; then
        cp env.example .env
        echo "✅ Created .env file from template"
    else
        echo "⚠️  env.example not found, creating basic .env file"
        cat > .env << EOF
# Environment Variables Configuration
OPENAI_API_KEY=your_openai_api_key_here
GOOGLE_CALENDAR_CREDENTIALS_PATH=./credentials/google_calendar_credentials.json
SECRET_KEY=your_secret_key_here
DEBUG=true
HOST=0.0.0.0
PORT=8000
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
LOG_LEVEL=INFO
EOF
    fi
else
    echo "✅ .env file already exists"
fi

# Create logs directory
echo "📁 Creating logs directory..."
mkdir -p logs

# Create credentials directory
echo "📁 Creating credentials directory..."
mkdir -p credentials

echo ""
echo "🎉 Setup completed successfully!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Edit the .env file with your actual API keys:"
echo "   - OPENAI_API_KEY: Get from https://platform.openai.com/api-keys"
echo "   - SECRET_KEY: Generate with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
echo "   - GOOGLE_CALENDAR_CREDENTIALS_PATH: Download from Google Cloud Console"
echo ""
echo "2. Start the development server:"
echo "   python run.py"
echo ""
echo "3. Access the application:"
echo "   - API: http://localhost:8000"
echo "   - Interactive docs: http://localhost:8000/docs"
echo "   - Health check: http://localhost:8000/health"
echo ""
echo "Happy coding! 💕"
