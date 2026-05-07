# Medicinal Plant Identification - Auto Startup Script (PowerShell)
# This script starts the Flask application and opens the browser

# Get the script's directory
$scriptPath = Split-Path -Parent -Path $MyInvocation.MyCommand.Definition
Set-Location $scriptPath

# Activate virtual environment
& ".\\.venv\\Scripts\\Activate.ps1"

# Start the Flask app in background
Write-Host "Starting Flask application..." -ForegroundColor Green
Write-Host "The app will be available at http://127.0.0.1:5000" -ForegroundColor Cyan

# Run Flask
& python app.py
