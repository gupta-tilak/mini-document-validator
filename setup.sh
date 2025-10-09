#!/bin/bash

# Setup script for Insurance Document Validator
# This script helps set up the project quickly

set -e  # Exit on error

echo "🚀 Setting up Insurance Document Validator"
echo "=========================================="

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✅ Found Python $python_version"

# Check for Python 3.12+
required_version="3.12"
if python3 -c "import sys; exit(0 if sys.version_info >= (3, 12) else 1)"; then
    echo "✅ Python version is compatible"
else
    echo "❌ Python 3.12+ is required"
    echo "Please install Python 3.12 or higher"
    exit 1
fi

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
if [ -d ".venv" ]; then
    echo "⚠️  Virtual environment already exists, skipping..."
else
    python3 -m venv .venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "🔌 Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip -q

# Install dependencies
echo ""
echo "📚 Installing dependencies..."
pip install -e . -q
echo "✅ Main dependencies installed"

# Install dev dependencies
echo ""
read -p "Do you want to install dev dependencies (pytest, black, ruff)? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    pip install -e ".[dev]" -q
    echo "✅ Dev dependencies installed"
fi

# Setup environment file
echo ""
echo "🔧 Setting up environment variables..."
if [ -f ".env" ]; then
    echo "⚠️  .env file already exists, skipping..."
else
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your Gemini API key!"
    echo "   Get your free API key from: https://aistudio.google.com/apikey"
    echo ""
    read -p "Do you want to open .env now? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        ${EDITOR:-nano} .env
    fi
fi

# Run tests
echo ""
read -p "Do you want to run tests? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🧪 Running tests..."
    pytest -v
fi

# Final instructions
echo ""
echo "=========================================="
echo "✅ Setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Activate the virtual environment:"
echo "   source .venv/bin/activate"
echo ""
echo "2. Make sure your Gemini API key is set in .env:"
echo "   GEMINI_API_KEY=your-key-here"
echo ""
echo "3. Start the server:"
echo "   python main.py"
echo ""
echo "4. Test the API:"
echo "   python test_api_manually.py"
echo ""
echo "5. Or visit the interactive docs:"
echo "   http://localhost:8000/docs"
echo ""
echo "Happy coding! 🎉"
