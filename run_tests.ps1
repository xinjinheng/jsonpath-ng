#!/usr/bin/env pwsh

# PowerShell script to run tests
Write-Host "Running tests..."

# Change to the script directory
Set-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Definition)

# Run the test file
python "test_complete.py"

# Check exit code
if ($LASTEXITCODE -eq 0) {
    Write-Host "Tests passed!"
} else {
    Write-Host "Tests failed! Exit code: $LASTEXITCODE"
}
