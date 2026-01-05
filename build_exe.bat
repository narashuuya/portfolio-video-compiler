@echo off
echo ========================================
echo  Portfolio Video Compiler - Build Tool
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

echo [1/3] Installing PyInstaller...
pip install pyinstaller --quiet

echo [2/3] Building executable...
pyinstaller --onefile --windowed --name "PortfolioCompiler" --icon=NONE portfolio_gui.py

echo [3/3] Cleaning up...
rmdir /s /q build 2>nul
del /q *.spec 2>nul

echo.
echo ========================================
echo  BUILD COMPLETE!
echo ========================================
echo.
echo Your portable EXE is located at:
echo   dist\PortfolioCompiler.exe
echo.
echo You can copy this EXE anywhere and run it!
echo (Make sure FFmpeg is installed on the system)
echo.
pause

