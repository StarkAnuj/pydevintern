@echo off
REM Quick Setup Script for Video Chapter Generator (Windows)

echo 🎬 Video Chapter Generator - Quick Setup
echo ========================================

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

echo ✅ Python found

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements-prod.txt

echo.
echo 🎉 Setup complete!
echo.
echo 🚀 Quick start commands:
echo    venv\Scripts\activate              # Activate environment
echo    python main.py --demo              # Run demo
echo    python main.py your_video.mp4      # Process video
echo    python main.py --web               # Start web interface
echo.
echo 📚 See README.md for detailed documentation
pause