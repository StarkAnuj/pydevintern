#!/bin/bash
# Quick Setup Script for Video Chapter Generator

echo "🎬 Video Chapter Generator - Quick Setup"
echo "========================================"

# Check Python version
python3 --version 2>/dev/null || { echo "❌ Python 3 not found. Please install Python 3.8+"; exit 1; }

echo "✅ Python found"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements-prod.txt

echo ""
echo "🎉 Setup complete!"
echo ""
echo "🚀 Quick start commands:"
echo "   source venv/bin/activate          # Activate environment"
echo "   python main.py --demo             # Run demo"
echo "   python main.py your_video.mp4     # Process video"
echo "   python main.py --web              # Start web interface"
echo ""
echo "📚 See README.md for detailed documentation"