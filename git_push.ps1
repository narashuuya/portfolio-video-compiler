# Portfolio Video Compiler - Git Push Script
# Run this script to easily commit and push changes to GitHub

Write-Host "========================================"
Write-Host "  Portfolio Video Compiler - Git Push"
Write-Host "========================================" 
Write-Host ""

Set-Location $PSScriptRoot

# Check for changes
$status = git status --porcelain

if (-not $status) {
    Write-Host "No changes detected. Nothing to commit." -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 0
}

Write-Host "Changes detected:" -ForegroundColor Cyan
Write-Host "-----------------"
git status --short
Write-Host ""

# Ask for commit message
$commitMsg = Read-Host "Enter commit message (or press Enter for auto-message)"

if ([string]::IsNullOrWhiteSpace($commitMsg)) {
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm"
    $commitMsg = "Update: $timestamp"
}

Write-Host ""
Write-Host "Committing with message: `"$commitMsg`"" -ForegroundColor Green
Write-Host ""

# Add all changes
git add -A

# Commit
git commit -m $commitMsg

# Push to GitHub
Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Cyan
git push origin master

Write-Host ""
Write-Host "========================================"
Write-Host "  Done! Changes pushed to GitHub." -ForegroundColor Green
Write-Host "========================================"
Write-Host ""
Read-Host "Press Enter to exit"

