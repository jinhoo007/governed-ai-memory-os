# Setup script for Governed AI Memory OS

Write-Host "Initializing Governed AI Memory OS Setup..." -ForegroundColor Cyan

# 1. Check for Ollama
if (!(Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "WARNING: Ollama not found. Please install it from https://ollama.com/" -ForegroundColor Yellow
} else {
    Write-Host "Ollama found. Pulling required models..." -ForegroundColor Green
    ollama pull phi3:mini
    ollama pull all-minilm
}

# 2. Setup Virtual Environment
if (!(Test-Path venv)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv venv
}

# 3. Install Dependencies
Write-Host "Installing dependencies..." -ForegroundColor Cyan
.\venv\Scripts\pip install -r requirements.txt

# 4. Initialize Data Directories
$dirs = @("data/chroma", "data/chroma_storage")
foreach ($dir in $dirs) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force
    }
}

Write-Host "Setup Complete! To start the system, run:" -ForegroundColor Green
Write-Host ".\venv\Scripts\python -m uvicorn app.api.main:app --reload" -ForegroundColor White
