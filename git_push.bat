@echo off
setlocal enabledelayedexpansion

echo ========================================
echo   Portfolio Video Compiler - Git Push
echo ========================================
echo.

cd /d "%~dp0"

REM Check for changes
git status --porcelain > temp_status.txt
set /p STATUS=<temp_status.txt
del temp_status.txt

if "%STATUS%"=="" (
    echo No changes detected. Nothing to commit.
    echo.
    pause
    exit /b 0
)

echo Changes detected:
echo -----------------
git status --short
echo.

REM Ask for commit message
set /p COMMIT_MSG="Enter commit message (or press Enter for auto-message): "

if "%COMMIT_MSG%"=="" (
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do set DATE=%%c-%%a-%%b
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do set TIME=%%a:%%b
    set COMMIT_MSG=Update: !DATE! !TIME!
)

echo.
echo Committing with message: "%COMMIT_MSG%"
echo.

REM Add all changes
git add -A

REM Commit
git commit -m "%COMMIT_MSG%"

REM Push to GitHub
echo.
echo Pushing to GitHub...
git push origin master

echo.
echo ========================================
echo   Done! Changes pushed to GitHub.
echo ========================================
echo.
pause

