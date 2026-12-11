<#
.SYNOPSIS
    Wrapper PowerShell para create_pr.py (Despacho Determinístico de PRs com Identidade de Serviço - DEC-050/DEC-051).

.EXAMPLE
    .\create-pr.ps1 --title "docs: solution definition" --body "Resumo executivo..."
#>

param (
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ForwardArgs
)

$ErrorActionPreference = "Stop"

$ScriptDir = $PSScriptRoot
$PyScript = Join-Path $ScriptDir "create_pr.py"

if (-not (Test-Path $PyScript)) {
    Write-Error "Script canônico create_pr.py não encontrado em $PyScript"
    exit 1
}

$PythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) { $PythonCmd = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $PythonCmd = "py" }
elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $PythonCmd = "python3" }

if (-not $PythonCmd) {
    Write-Error "Python 3 não foi localizado no PATH. create_pr.py requer Python 3.10+."
    exit 1
}

& $PythonCmd $PyScript @ForwardArgs
exit $LASTEXITCODE
