# Start the FastAPI backend
Set-Location "$PSScriptRoot\backend"

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env — add your GEMINI_API_KEY to backend\.env before running"
    Write-Host "Get a free key at: https://aistudio.google.com/apikey"
    exit 1
}

uvicorn main:app --reload --port 8000
