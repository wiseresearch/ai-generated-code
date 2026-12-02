$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$MySqlD = "C:\Program Files\MySQL\MySQL Server 9.5\bin\mysqld.exe"
$DataDir = Join-Path $ProjectRoot "mysql-data"
$DbPort = 3307
$WebPort = 5000

Set-Location $ProjectRoot

if (-not (Test-Path $Python)) {
    python -m venv .venv
    & $Python -m pip install -r requirements.txt
}

if (-not (Test-Path $DataDir)) {
    New-Item -ItemType Directory -Force -Path $DataDir | Out-Null
    & $MySqlD --no-defaults --initialize-insecure --console --datadir="$DataDir"
}

$dbListening = Get-NetTCPConnection -LocalPort $DbPort -ErrorAction SilentlyContinue |
    Where-Object { $_.State -eq "Listen" }

if (-not $dbListening) {
    Start-Process -FilePath $MySqlD `
        -ArgumentList @("--no-defaults", "--datadir=$DataDir", "--port=$DbPort", "--bind-address=127.0.0.1", "--mysqlx=0", "--console") `
        -WorkingDirectory $ProjectRoot `
        -WindowStyle Hidden `
        -RedirectStandardOutput "mysql-project.out.log" `
        -RedirectStandardError "mysql-project.err.log"

    Start-Sleep -Seconds 5
}

& $Python check_db.py
if ($LASTEXITCODE -ne 0) {
    & $Python init_db.py
}

$webListening = Get-NetTCPConnection -LocalPort $WebPort -ErrorAction SilentlyContinue |
    Where-Object { $_.State -eq "Listen" }

if (-not $webListening) {
    Start-Process -FilePath $Python `
        -ArgumentList "app.py" `
        -WorkingDirectory $ProjectRoot `
        -WindowStyle Hidden `
        -RedirectStandardOutput "flask.out.log" `
        -RedirectStandardError "flask.err.log"

    Start-Sleep -Seconds 2
}

& $Python check_db.py
Start-Process "http://127.0.0.1:$WebPort"
Write-Host "Application lancee: http://127.0.0.1:$WebPort"
