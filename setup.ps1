# DeepHarvest - Windows developer setup
param([switch]$Check)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot

$VenvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$Extensions = @('ms-python.python', 'ms-toolsai.jupyter')
$Requirements = Join-Path $PSScriptRoot 'requirements.txt'

function Find-Python {
    # Inspect installed interpreters without invoking Store aliases or auto-installing launchers.
    $Candidates = @()
    foreach ($Root in @('HKCU:\Software\Python\PythonCore', 'HKLM:\Software\Python\PythonCore')) {
        if (Test-Path $Root) {
            foreach ($Key in @(Get-ChildItem $Root | Where-Object { $_.PSChildName -like '3.12*' })) {
                $Install = Join-Path $Key.PSPath 'InstallPath'
                if (Test-Path $Install) {
                    $Reg = Get-Item $Install
                    $Exe = $Reg.GetValue('ExecutablePath')
                    $Dir = $Reg.GetValue('')
                    if ($Exe) { $Candidates += $Exe }
                    if ($Dir) { $Candidates += (Join-Path $Dir 'python.exe') }
                }
            }
        }
    }
    $Candidates += "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
    $Candidates += "$env:ProgramFiles\Python312\python.exe"
    foreach ($Name in @('python3.12.exe', 'python.exe')) {
        $Cmd = Get-Command $Name -CommandType Application -ErrorAction SilentlyContinue
        if ($Cmd -and $Cmd.Source -notlike '*\WindowsApps\*') { $Candidates += $Cmd.Source }
    }
    foreach ($Candidate in ($Candidates | Select-Object -Unique)) {
        if ($Candidate -and (Test-Path -LiteralPath $Candidate -PathType Leaf)) {
            $Base = & $Candidate -c "import sys, struct; ok = sys.version_info[:2] == (3,12) and struct.calcsize('P') == 8; print(sys._base_executable) if ok else None; sys.exit(0 if ok else 1)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $Base -and (Test-Path -LiteralPath $Base)) { return [string]$Base }
        }
    }
    return $null
}

function Find-Code {
    $Cmd = Get-Command code.cmd -CommandType Application -ErrorAction SilentlyContinue
    if ($Cmd) { return $Cmd.Source }
    foreach ($Candidate in @("$env:LOCALAPPDATA\Programs\Microsoft VS Code\bin\code.cmd", "$env:ProgramFiles\Microsoft VS Code\bin\code.cmd", "${env:ProgramFiles(x86)}\Microsoft VS Code\bin\code.cmd")) {
        if (Test-Path -LiteralPath $Candidate) { return $Candidate }
    }
    return $null
}

function Install-App([string]$Id, [string]$Name) {
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) {
        throw "WinGet is missing. Install or update App Installer from Microsoft Store, then run setup again. Required: $Name."
    }
    Write-Host "     Installing $Name with WinGet..." -ForegroundColor Cyan
    & winget.exe install --id $Id --exact --source winget --architecture x64 --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { throw "Could not install $Name (WinGet exit code $LASTEXITCODE). Check the message above and run setup again." }
}

function Get-Extensions([string]$Code) {
    $List = @(& $Code --list-extensions)
    if ($LASTEXITCODE -ne 0) { throw 'VS Code extension check failed.' }
    return $List
}

function Test-Venv {
    if (-not (Test-Path -LiteralPath $VenvPython)) { return $false }
    & $VenvPython -c "import sys,struct; sys.exit(0 if sys.version_info[:2] == (3,12) and struct.calcsize('P') == 8 and sys.prefix != sys.base_prefix else 1)" 2>$null | Out-Null
    return ($LASTEXITCODE -eq 0)
}

function Test-Packages {
    if (-not (Test-Venv)) { return $false }
    if (-not (Test-Path -LiteralPath $Requirements)) { return $false }
    # The requirements file uses exact name==version pins.
    $Verify = @'
import sys
from importlib.metadata import version, PackageNotFoundError
from pathlib import Path
ok = True
for line in Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines():
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    name, expected = line.split('==', 1)
    try:
        actual = version(name)
    except PackageNotFoundError:
        actual = 'missing'
    if actual != expected:
        print(f'{name}: {actual} (expected {expected})')
        ok = False
sys.exit(0 if ok else 1)
'@
    & $VenvPython -c $Verify $Requirements | Out-Host
    if ($LASTEXITCODE -ne 0) { return $false }
    $PipCheck = @(& $VenvPython -m pip check)
    if ($LASTEXITCODE -ne 0) {
        $PipCheck | Out-Host
        return $false
    }
    & $VenvPython -c "import numpy,pandas,matplotlib,seaborn,scipy,sklearn,xgboost,joblib,ipykernel,flask" | Out-Host
    return ($LASTEXITCODE -eq 0)
}

function Show-Status([string]$Name, [bool]$Ready) {
    if ($Ready) { Write-Host "[OK] $Name" -ForegroundColor Green }
    else { Write-Host "[NEEDS SETUP] $Name" -ForegroundColor Yellow }
}

function Show-Step([int]$Number, [string]$Name) {
    Write-Host ''
    Write-Host "[$Number/5] $Name" -ForegroundColor Cyan
}

function Show-OK([string]$Message) {
    Write-Host "      [OK] $Message" -ForegroundColor Green
}

function Show-Banner([string]$Heading, [ConsoleColor]$Color) {
    Write-Host ''
    Write-Host '====================================================' -ForegroundColor $Color
    Write-Host "  $Heading" -ForegroundColor $Color
    Write-Host '====================================================' -ForegroundColor $Color
}

try {
    if ($Check) {
        Show-Banner 'DeepHarvest | Environment Check' Cyan
        Write-Host 'Check only - no installations or changes.'
    } else {
        Show-Banner 'DeepHarvest | Development Setup' Green
        Write-Host 'Preparing your local development environment...'
    }

    $Python = Find-Python
    $Code = Find-Code
    if ($Check) {
        $Installed = @()
        if ($Code) { $Installed = @(Get-Extensions $Code) }
        Show-Status 'Python 3.12 (64-bit)' ([bool]$Python)
        Show-Status 'VS Code' ([bool]$Code)
        $Ready = [bool]($Python -and $Code)
        foreach ($Extension in $Extensions) {
            $Present = $Installed -contains $Extension
            Show-Status $Extension $Present
            $Ready = $Ready -and $Present
        }
        $VenvReady = Test-Venv
        Show-Status '.venv (Python 3.12)' $VenvReady
        $PackagesReady = Test-Packages
        Show-Status 'Required Python packages' $PackagesReady
        if ($Ready -and $VenvReady -and $PackagesReady) {
            Show-Banner 'Environment Check Passed!' Green
            exit 0
        }
        Show-Banner 'Environment Needs Setup' Yellow
        Write-Host 'Run setup.ps1 without -Check to install missing requirements.'
        exit 1
    }

    if (-not (Test-Path -LiteralPath $Requirements)) { throw 'The requirements file is missing.' }
    Show-Step 1 'Checking Python'
    if (-not $Python) {
        Install-App 'Python.Python.3.12' 'Python 3.12 (64-bit)'
        $Python = Find-Python
        if (-not $Python) { throw 'Python was installed but not detected. Restart PowerShell or VS Code and rerun setup.' }
    }
    $PythonVersion = & $Python --version
    if ($LASTEXITCODE -ne 0) { throw 'Could not read Python version.' }
    Show-OK "$PythonVersion (64-bit)"

    Show-Step 2 'Checking VS Code and extensions'
    if (-not $Code) {
        Install-App 'Microsoft.VisualStudioCode' 'Visual Studio Code'
        $Code = Find-Code
        if (-not $Code) { throw 'VS Code was installed but not detected. Restart PowerShell and rerun setup.' }
    }
    Show-OK 'Visual Studio Code'
    $Installed = @(Get-Extensions $Code)
    foreach ($Extension in $Extensions) {
        if ($Installed -notcontains $Extension) {
            Write-Host "      Installing $Extension..." -ForegroundColor Cyan
            & $Code --install-extension $Extension
            if ($LASTEXITCODE -ne 0) { throw "Extension installation failed: $Extension" }
        }
    }
    $Installed = @(Get-Extensions $Code)
    foreach ($Extension in $Extensions) {
        if ($Installed -notcontains $Extension) { throw "Extension was not detected: $Extension" }
        Show-OK $Extension
    }

    Show-Step 3 'Preparing virtual environment'
    if (-not (Test-Path '.venv')) {
        & $Python -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Could not create .venv.' }
    }
    if (-not (Test-Venv)) {
        throw 'Existing .venv is invalid or uses a different Python version. Rename or remove it yourself, then rerun setup.'
    }
    Show-OK '.venv is ready'

    Show-Step 4 'Installing Python libraries'
    Write-Host "      Using $(Split-Path -Leaf $Requirements)"
    Write-Host '      Installing packages (quiet mode)...'
    & $VenvPython -m pip install --quiet --disable-pip-version-check --progress-bar off -r $Requirements
    if ($LASTEXITCODE -ne 0) { throw 'Package installation failed.' }
    Show-OK 'Required packages installed'

    Show-Step 5 'Verifying the environment'
    if (-not (Test-Packages)) { throw 'Package verification failed.' }
    Show-OK 'Package versions match requirements'
    Show-OK 'Dependency check passed'
    Show-OK 'All required library imports passed'

    Show-Banner 'Development Setup Completed Successfully!' Green
    Write-Host '  DeepHarvest is ready for development.' -ForegroundColor Green
    Write-Host '  Select .venv as the Python interpreter and notebook kernel.'
    Write-Host ''
    exit 0
} catch {
    Show-Banner 'Development Setup Failed' Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host 'Fix the issue above and rerun setup.' -ForegroundColor Yellow
    exit 1
}
