<#
.SYNOPSIS
    ACW_v2 Development Server Startup Script

.DESCRIPTION
    Launches both FastAPI backend and React/Vite frontend servers with:
    - Smart dependency management (hash-based caching)
    - Health checking before browser launch
    - Graceful shutdown with Ctrl+C
    - Real-time colored logs from both servers

.PARAMETER ForceInstall
    Force reinstall all dependencies, ignoring cache

.PARAMETER NoBrowser
    Don't open browser automatically after servers start

.PARAMETER Verbose
    Show detailed output during startup

.EXAMPLE
    .\start.ps1
    .\start.ps1 -ForceInstall
    .\start.ps1 -NoBrowser -Verbose
#>

[CmdletBinding()]
param(
    [switch]$ForceInstall,
    [switch]$NoBrowser
)

# Script configuration
$ErrorActionPreference = "Stop"
$script:BackendProcess = $null
$script:FrontendJob = $null
$script:BackendHealthy = $false
$script:FrontendHealthy = $false

# Paths
$ProjectRoot = $PSScriptRoot
$BackendDir = $ProjectRoot
$FrontendDir = Join-Path $ProjectRoot "frontend"
$VenvDir = Join-Path $ProjectRoot ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$LogsDir = Join-Path $ProjectRoot "logs"
$CacheDir = Join-Path $ProjectRoot ".install-cache"
$BackendLog = Join-Path $LogsDir "backend.log"
$FrontendLog = Join-Path $LogsDir "frontend.log"
$RequirementsFile = Join-Path $ProjectRoot "requirements.txt"
$PackageJsonFile = Join-Path $FrontendDir "package.json"
$PipCacheFile = Join-Path $CacheDir "pip.hash"
$NpmCacheFile = Join-Path $CacheDir "npm.hash"

# Server configuration
$BackendPort = 8000
$FrontendPort = 5173
$BackendHealthUrl = "http://127.0.0.1:$BackendPort/health"
$FrontendUrl = "http://localhost:$FrontendPort"
$HealthCheckTimeout = 30

#region Helper Functions

function Write-ColorOutput {
    param(
        [string]$Message,
        [string]$Type = "Info"
    )

    $timestamp = Get-Date -Format "HH:mm:ss"

    switch ($Type) {
        "Success" { Write-Host "[OK] " -ForegroundColor Green -NoNewline; Write-Host $Message }
        "Error"   { Write-Host "[X] " -ForegroundColor Red -NoNewline; Write-Host $Message }
        "Warning" { Write-Host "[!] " -ForegroundColor Yellow -NoNewline; Write-Host $Message }
        "Info"    { Write-Host "[i] " -ForegroundColor Cyan -NoNewline; Write-Host $Message }
        "Header"  { Write-Host "`n$Message" -ForegroundColor Cyan }
        default   { Write-Host $Message }
    }
}

function Write-SectionHeader {
    param([string]$Title)
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host $Title -ForegroundColor Cyan
    Write-Host "========================================`n" -ForegroundColor Cyan
}

function Test-Port {
    param([int]$Port)

    try {
        $connection = Test-NetConnection -ComputerName localhost -Port $Port -InformationLevel Quiet -WarningAction SilentlyContinue
        return $connection
    } catch {
        return $false
    }
}

function Get-ProcessOnPort {
    param([int]$Port)

    try {
        $netstat = netstat -ano | Select-String ":$Port"
        if ($netstat) {
            $line = $netstat[0].ToString().Trim() -split '\s+'
            $pid = $line[-1]
            $process = Get-Process -Id $pid -ErrorAction SilentlyContinue
            return $process
        }
    } catch {
        return $null
    }
    return $null
}

function Stop-ProcessOnPort {
    param([int]$Port)

    $process = Get-ProcessOnPort -Port $Port
    if ($process) {
        Write-ColorOutput "Port $Port is in use by $($process.ProcessName) (PID: $($process.Id))" -Type "Warning"
        $response = Read-Host "Kill this process? (y/n)"
        if ($response -eq 'y') {
            Stop-Process -Id $process.Id -Force
            Start-Sleep -Seconds 2
            return $true
        }
        return $false
    }
    return $true
}

function Get-FileHashString {
    param([string]$FilePath)

    if (Test-Path $FilePath) {
        $hash = Get-FileHash -Path $FilePath -Algorithm SHA256
        return $hash.Hash
    }
    return $null
}

function Test-DependenciesChanged {
    param(
        [string]$RequirementsFile,
        [string]$CacheFile
    )

    $currentHash = Get-FileHashString -FilePath $RequirementsFile

    if (-not (Test-Path $CacheFile)) {
        return $true
    }

    $cachedHash = Get-Content -Path $CacheFile -ErrorAction SilentlyContinue
    return ($currentHash -ne $cachedHash)
}

function Save-DependencyHash {
    param(
        [string]$RequirementsFile,
        [string]$CacheFile
    )

    $hash = Get-FileHashString -FilePath $RequirementsFile
    if ($hash) {
        New-Item -Path (Split-Path $CacheFile) -ItemType Directory -Force | Out-Null
        Set-Content -Path $CacheFile -Value $hash
    }
}

function Wait-ForHealthCheck {
    param(
        [string]$Url,
        [int]$TimeoutSeconds = 30,
        [string]$ServiceName = "Service"
    )

    Write-ColorOutput "Waiting for $ServiceName to be ready..." -Type "Info"

    $elapsed = 0
    while ($elapsed -lt $TimeoutSeconds) {
        try {
            # Use -Proxy "" to bypass proxy settings that might cause localhost issues
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 2 -Proxy "" -ErrorAction Stop
            if ($response.StatusCode -eq 200) {
                return $true
            }
        } catch {
            # Service not ready yet - ignore error
        }

        Start-Sleep -Seconds 1
        $elapsed++

        if ($VerbosePreference -eq 'Continue') {
            Write-Host "." -NoNewline
        }
    }

    if ($VerbosePreference -eq 'Continue') {
        Write-Host ""
    }

    return $false
}

function Start-BackendServer {
    Write-ColorOutput "Starting backend server..." -Type "Info"

    # Ensure logs directory exists
    New-Item -Path $LogsDir -ItemType Directory -Force | Out-Null

    # Start backend process
    $processInfo = New-Object System.Diagnostics.ProcessStartInfo
    $processInfo.FileName = $VenvPython
    $processInfo.Arguments = "-m uvicorn app.api.main:app --host 0.0.0.0 --port $BackendPort --reload"
    $processInfo.WorkingDirectory = $BackendDir
    $processInfo.RedirectStandardOutput = $true
    $processInfo.RedirectStandardError = $true
    $processInfo.UseShellExecute = $false
    $processInfo.CreateNoWindow = $true

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $processInfo

    # Set up output handlers
    $outputHandler = {
        param($sender, $e)
        if ($e.Data) {
            $line = $e.Data
            Add-Content -Path $BackendLog -Value $line
            Write-Host "[BACKEND] " -ForegroundColor Magenta -NoNewline
            Write-Host $line
        }
    }

    Register-ObjectEvent -InputObject $process -EventName OutputDataReceived -Action $outputHandler | Out-Null
    Register-ObjectEvent -InputObject $process -EventName ErrorDataReceived -Action $outputHandler | Out-Null

    # Start the process
    $process.Start() | Out-Null
    $process.BeginOutputReadLine()
    $process.BeginErrorReadLine()

    $script:BackendProcess = $process

    Write-ColorOutput "Backend started (PID: $($process.Id))" -Type "Success"

    # Wait for health check
    if (Wait-ForHealthCheck -Url $BackendHealthUrl -TimeoutSeconds $HealthCheckTimeout -ServiceName "Backend") {
        $script:BackendHealthy = $true
        Write-ColorOutput "Backend health check passed" -Type "Success"
        return $true
    } else {
        Write-ColorOutput "Backend health check failed after $HealthCheckTimeout seconds" -Type "Error"
        Write-ColorOutput "Check logs at: $BackendLog" -Type "Info"

        # Show last 20 lines of log
        if (Test-Path $BackendLog) {
            Write-Host "`nLast 20 lines of backend log:" -ForegroundColor Yellow
            Get-Content $BackendLog -Tail 20 | ForEach-Object { Write-Host $_ }
        }

        return $false
    }
}

function Start-FrontendServer {
    Write-ColorOutput "Starting frontend server..." -Type "Info"

    # Ensure logs directory exists
    New-Item -Path $LogsDir -ItemType Directory -Force | Out-Null

    # Start frontend as a background job
    $script:FrontendJob = Start-Job -ScriptBlock {
        param($FrontendDir, $LogFile)

        Set-Location $FrontendDir

        # Redirect both stdout and stderr to log file
        npm run dev 2>&1 | Tee-Object -FilePath $LogFile

    } -ArgumentList $FrontendDir, $FrontendLog

    Write-ColorOutput "Frontend started (Job ID: $($script:FrontendJob.Id))" -Type "Success"

    # Wait for frontend to be ready (check if port is listening)
    Write-ColorOutput "Waiting for frontend to be ready..." -Type "Info"

    $elapsed = 0
    while ($elapsed -lt $HealthCheckTimeout) {
        if (Test-Port -Port $FrontendPort) {
            $script:FrontendHealthy = $true
            Write-ColorOutput "Frontend ready" -Type "Success"
            return $true
        }

        Start-Sleep -Seconds 1
        $elapsed++
    }

    Write-ColorOutput "Frontend startup timed out after $HealthCheckTimeout seconds" -Type "Error"
    Write-ColorOutput "Check logs at: $FrontendLog" -Type "Info"

    return $false
}

function Stop-Servers {
    Write-Host "`n"
    Write-ColorOutput "Shutting down servers..." -Type "Info"

    # Stop backend process
    if ($script:BackendProcess -and -not $script:BackendProcess.HasExited) {
        try {
            Write-ColorOutput "Stopping backend server..." -Type "Info"
            $script:BackendProcess.Kill()
            $script:BackendProcess.WaitForExit(5000)
            Write-ColorOutput "Backend stopped" -Type "Success"
        } catch {
            Write-ColorOutput "Error stopping backend: $_" -Type "Warning"
        }
    }

    # Stop frontend job
    if ($script:FrontendJob) {
        try {
            Write-ColorOutput "Stopping frontend server..." -Type "Info"
            Stop-Job -Job $script:FrontendJob -ErrorAction SilentlyContinue
            Remove-Job -Job $script:FrontendJob -Force -ErrorAction SilentlyContinue
            Write-ColorOutput "Frontend stopped" -Type "Success"
        } catch {
            Write-ColorOutput "Error stopping frontend: $_" -Type "Warning"
        }
    }

    # Cleanup any remaining processes on ports
    Start-Sleep -Seconds 1

    $backendProc = Get-ProcessOnPort -Port $BackendPort
    if ($backendProc) {
        Stop-Process -Id $backendProc.Id -Force -ErrorAction SilentlyContinue
    }

    $frontendProc = Get-ProcessOnPort -Port $FrontendPort
    if ($frontendProc) {
        Stop-Process -Id $frontendProc.Id -Force -ErrorAction SilentlyContinue
    }

    Write-ColorOutput "Cleanup complete" -Type "Success"
}

#endregion

#region Main Script

# Set up Ctrl+C handler
$null = Register-EngineEvent -SourceIdentifier PowerShell.Exiting -Action {
    Stop-Servers
}

# Trap Ctrl+C
trap {
    Stop-Servers
    break
}

try {
    Write-SectionHeader "ACW_v2 Development Server Startup"

    #
    # 1. VALIDATION PHASE
    #
    Write-ColorOutput "Validating environment..." -Type "Header"

    # Check Python virtual environment
    if (Test-Path $VenvPython) {
        Write-ColorOutput "Python virtual environment found" -Type "Success"
    } else {
        Write-ColorOutput "Python virtual environment not found at: $VenvDir" -Type "Error"
        Write-ColorOutput "Please run: python -m venv .venv" -Type "Info"
        exit 1
    }

    # Check Node.js
    try {
        $nodeVersion = node --version 2>$null
        Write-ColorOutput "Node.js installation found ($nodeVersion)" -Type "Success"
    } catch {
        Write-ColorOutput "Node.js not found" -Type "Error"
        Write-ColorOutput "Please install Node.js from https://nodejs.org/" -Type "Info"
        exit 1
    }

    # Check .env files (warn but don't block)
    $backendEnv = Join-Path $ProjectRoot ".env"
    if (Test-Path $backendEnv) {
        Write-ColorOutput "Backend .env file exists" -Type "Success"
    } else {
        Write-ColorOutput "Backend .env file not found (optional)" -Type "Warning"
        Write-ColorOutput "Create .env from .env.example if AWS credentials are needed" -Type "Info"
    }

    $frontendEnv = Join-Path $FrontendDir ".env"
    if (Test-Path $frontendEnv) {
        Write-ColorOutput "Frontend .env file exists" -Type "Success"
    } else {
        Write-ColorOutput "Frontend .env file not found (optional)" -Type "Warning"
    }

    # Check if ports are available
    if (Test-Port -Port $BackendPort) {
        if (-not (Stop-ProcessOnPort -Port $BackendPort)) {
            Write-ColorOutput "Cannot start: Port $BackendPort is in use" -Type "Error"
            exit 1
        }
    }

    if (Test-Port -Port $FrontendPort) {
        if (-not (Stop-ProcessOnPort -Port $FrontendPort)) {
            Write-ColorOutput "Cannot start: Port $FrontendPort is in use" -Type "Error"
            exit 1
        }
    }

    Write-ColorOutput "Port $BackendPort available" -Type "Success"
    Write-ColorOutput "Port $FrontendPort available" -Type "Success"

    #
    # 2. DEPENDENCY MANAGEMENT
    #
    Write-Host ""
    Write-ColorOutput "Checking dependencies..." -Type "Header"

    # Create cache directory
    New-Item -Path $CacheDir -ItemType Directory -Force | Out-Null

    # Python dependencies
    if ($ForceInstall -or (Test-DependenciesChanged -RequirementsFile $RequirementsFile -CacheFile $PipCacheFile)) {
        Write-ColorOutput "Installing Python dependencies..." -Type "Info"

        Push-Location $BackendDir
        try {
            & $VenvPython -m pip install --quiet --upgrade pip
            & $VenvPython -m pip install --quiet -r $RequirementsFile

            if ($LASTEXITCODE -eq 0) {
                Save-DependencyHash -RequirementsFile $RequirementsFile -CacheFile $PipCacheFile
                Write-ColorOutput "Python dependencies installed" -Type "Success"
            } else {
                Write-ColorOutput "Failed to install Python dependencies" -Type "Error"
                exit 1
            }
        } finally {
            Pop-Location
        }
    } else {
        Write-ColorOutput "Python dependencies up to date" -Type "Success"
    }

    # Node dependencies
    if ($ForceInstall -or (Test-DependenciesChanged -RequirementsFile $PackageJsonFile -CacheFile $NpmCacheFile)) {
        Write-ColorOutput "Installing Node dependencies..." -Type "Info"

        Push-Location $FrontendDir
        try {
            npm install --silent 2>&1 | Out-Null

            if ($LASTEXITCODE -eq 0) {
                Save-DependencyHash -RequirementsFile $PackageJsonFile -CacheFile $NpmCacheFile
                Write-ColorOutput "Node dependencies installed" -Type "Success"
            } else {
                Write-ColorOutput "Failed to install Node dependencies" -Type "Error"
                Write-ColorOutput "Try running: cd frontend; npm install" -Type "Info"
                exit 1
            }
        } finally {
            Pop-Location
        }
    } else {
        Write-ColorOutput "Node dependencies up to date" -Type "Success"
    }

    #
    # 3. SERVER STARTUP
    #
    Write-Host ""

    # Start backend
    if (-not (Start-BackendServer)) {
        Write-ColorOutput "Failed to start backend server" -Type "Error"
        Stop-Servers
        exit 1
    }

    Write-Host ""

    # Start frontend
    if (-not (Start-FrontendServer)) {
        Write-ColorOutput "Failed to start frontend server" -Type "Error"
        Stop-Servers
        exit 1
    }

    #
    # 4. BROWSER LAUNCH
    #
    if (-not $NoBrowser -and $script:BackendHealthy -and $script:FrontendHealthy) {
        Write-Host ""
        Write-ColorOutput "Opening browser to $FrontendUrl..." -Type "Info"
        Start-Process $FrontendUrl
        Write-ColorOutput "Browser launched" -Type "Success"
    }

    #
    # 5. MONITORING
    #
    Write-SectionHeader "Both servers running!"
    Write-Host "Backend:  http://localhost:$BackendPort" -ForegroundColor Green
    Write-Host "Frontend: $FrontendUrl" -ForegroundColor Green
    Write-Host "API Docs: http://localhost:$BackendPort/docs" -ForegroundColor Green
    Write-Host ""
    Write-Host "Logs:"
    Write-Host "  Backend:  $BackendLog"
    Write-Host "  Frontend: $FrontendLog"
    Write-Host ""
    Write-ColorOutput "Press Ctrl+C to stop all servers" -Type "Warning"
    Write-Host "========================================`n" -ForegroundColor Cyan

    # Monitor frontend job output
    while ($true) {
        # Check if frontend job is still running
        if ($script:FrontendJob.State -eq "Failed" -or $script:FrontendJob.State -eq "Stopped") {
            Write-ColorOutput "Frontend server stopped unexpectedly" -Type "Error"
            break
        }

        # Check if backend process is still running
        if ($script:BackendProcess.HasExited) {
            Write-ColorOutput "Backend server stopped unexpectedly" -Type "Error"
            break
        }

        # Receive frontend job output
        $output = Receive-Job -Job $script:FrontendJob
        if ($output) {
            $output | ForEach-Object {
                Write-Host "[FRONTEND] " -ForegroundColor Blue -NoNewline
                Write-Host $_
            }
        }

        Start-Sleep -Milliseconds 500
    }

} catch {
    $errorMsg = $_.Exception.Message
    Write-ColorOutput "Error: $errorMsg" -Type "Error"
    Stop-Servers
    exit 1
} finally {
    # Ensure cleanup happens
    if ($script:BackendProcess -or $script:FrontendJob) {
        Stop-Servers
    }
}

#endregion
