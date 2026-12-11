param (
    [Parameter(Mandatory=$false, Position=0)]
    [string]$TargetProject = ".",

    [Parameter(Mandatory=$false)]
    [string]$Version = "",

    [Parameter(Mandatory=$false)]
    [string]$Source = ""
)

$ErrorActionPreference = "Stop"
$ResolvedTarget = (Resolve-Path $TargetProject).Path
$CacheDir = Join-Path $ResolvedTarget ".ai-standards"
$LockPath = Join-Path $ResolvedTarget ".ai-standards.lock"

# Tentar encontrar a raiz do framework a partir do script
$FrameworkRoot = Split-Path $PSScriptRoot -Parent
$CliScript = Join-Path $PSScriptRoot "ai_standards.py"

# 1. Tentar executar via CLI Python se disponivel
$PythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) { $PythonCmd = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $PythonCmd = "py" }
elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $PythonCmd = "python3" }

if ($PythonCmd -and (Test-Path $CliScript)) {
    Write-Host "[AI Standards] Executando atualizacao via CLI Python ($PythonCmd)..." -ForegroundColor Cyan
    $ArgsList = @($CliScript, "update", $ResolvedTarget)
    if ($Source) { $ArgsList += @("--source", $Source) }
    if ($Version) { $ArgsList += @("--version", $Version) }

    & $PythonCmd $ArgsList
    if ($LASTEXITCODE -eq 0) {
        exit 0
    }
    Write-Warning "Falha na execucao do Python. Tentando fallback nativo em PowerShell..."
}

# 2. Fallback nativo em PowerShell
Write-Host "[AI Standards] Atualizando via motor nativo PowerShell..." -ForegroundColor Cyan

# Ler lockfile se existir
$LockData = @{}
if (Test-Path $LockPath) {
    try {
        $LockData = Get-Content $LockPath -Raw | ConvertFrom-Json
    } catch {}
}

if (-not $Source) {
    if ($LockData.source -and ($LockData.source.StartsWith("http://") -or $LockData.source.StartsWith("https://") -or $LockData.source.StartsWith("git@"))) {
        $Source = $LockData.source
    } elseif ($env:AI_STANDARDS_REPO_URL) {
        $Source = $env:AI_STANDARDS_REPO_URL
    } else {
        $Source = "https://github.com/globo-agentic-lab/globo-agentic-framework.git"
    }
}

Write-Host "Fonte:  $Source"
Write-Host "Versao: $(if ($Version) { $Version } else { '(latest/head)' })"

$TempDir = Join-Path $env:TEMP ("ai_standards_update_" + [guid]::NewGuid().ToString().Substring(0,8))

try {
    # Clonar fonte em diretorio temporario (apenas usa --branch se -Version for passado explicitamente)
    $CloneArgs = @("clone", "--depth", "1")
    if ($Version -and $Version -ne "latest") { $CloneArgs += @("--branch", $Version) }
    $CloneArgs += @($Source, $TempDir)

    Write-Host "Baixando padroes..."
    & git $CloneArgs
    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao clonar repositorio a partir de $Source."
    }

    # Sincronizar diretorios canonicos em .ai-standards (excluindo stubs 'status: planned')
    $ManagedDirs = @("architecture", "design-system", "development", "devops", "documentation", "governance", "product", "security", "templates", "scripts", "schemas")
    foreach ($Dir in $ManagedDirs) {
        $SrcDir = Join-Path $TempDir $Dir
        $DestDir = Join-Path $CacheDir $Dir
        if (Test-Path $SrcDir) {
            if (Test-Path $DestDir) { Remove-Item -Recurse -Force $DestDir }
            Copy-Item -Path $SrcDir -Destination $DestDir -Recurse -Force
            Get-ChildItem -Path $DestDir -Filter "*.md" -Recurse -File | ForEach-Object {
                $Head = (Get-Content $_.FullName -TotalCount 10 -ErrorAction SilentlyContinue) -join "`n"
                if ($Head -match "(?m)^\s*status:\s*planned\s*$") {
                    Remove-Item $_.FullName -Force
                }
            }
            Get-ChildItem -Path $DestDir -Directory -Recurse | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
                if (-not (Get-ChildItem -Path $_.FullName -Force)) {
                    Remove-Item $_.FullName -Force
                }
            }
        }
    }

    $ManagedFiles = @("MATURITY.md", "VERSION")
    foreach ($File in $ManagedFiles) {
        $SrcFile = Join-Path $TempDir $File
        $DestFile = Join-Path $CacheDir $File
        if (Test-Path $SrcFile) {
            Copy-Item -Path $SrcFile -Destination $DestFile -Force
        }
    }

    # Atualizar cirurgicamente o AGENTS.md
    $Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    $TemplateAgents = Join-Path $TempDir "templates\project\AGENTS.md"
    $TargetAgents = Join-Path $ResolvedTarget "AGENTS.md"
    $BeginMarker = "<!-- BEGIN MANAGED: ai-standards -->"
    $EndMarker = "<!-- END MANAGED: ai-standards -->"

    if ((Test-Path $TemplateAgents) -and (Test-Path $TargetAgents)) {
        $TemplateContent = [System.IO.File]::ReadAllText($TemplateAgents, $Utf8NoBom).TrimStart([char]0xFEFF)
        $ExistingContent = [System.IO.File]::ReadAllText($TargetAgents, $Utf8NoBom).TrimStart([char]0xFEFF)

        if ($ExistingContent.Contains($BeginMarker) -and $ExistingContent.Contains($EndMarker) -and $TemplateContent.Contains($BeginMarker) -and $TemplateContent.Contains($EndMarker)) {
            $ManagedPattern = [regex]::Escape($BeginMarker) + "(?s).*?" + [regex]::Escape($EndMarker)
            $NewBlock = [regex]::Match($TemplateContent, $ManagedPattern).Value
            $Updated = [regex]::Replace($ExistingContent, $ManagedPattern, $NewBlock)
            [System.IO.File]::WriteAllText($TargetAgents, $Updated, $Utf8NoBom)
            Write-Host "  [+] Bloco gerenciado em AGENTS.md atualizado (customizacoes locais preservadas)" -ForegroundColor Green
        }
    }

    # Sincronizar CODEOWNERS na pasta .github
    $GithubDir = Join-Path $ResolvedTarget ".github"
    if (-not (Test-Path $GithubDir)) {
        New-Item -ItemType Directory -Path $GithubDir -Force | Out-Null
    }

    $TemplateCodeowners = Join-Path $TempDir "templates\project\CODEOWNERS"
    $TargetCodeowners = Join-Path $GithubDir "CODEOWNERS"
    if (Test-Path $TemplateCodeowners) {
        if (-not (Test-Path $TargetCodeowners)) {
            Copy-Item -Path $TemplateCodeowners -Destination $TargetCodeowners -Force
            Write-Host "  [+] Criado CODEOWNERS: $TargetCodeowners" -ForegroundColor Green
        } else {
            $ExistingCodeowners = Get-Content $TargetCodeowners -Raw
            if ($ExistingCodeowners -notmatch "/\.ai-standards/") {
                $CoContent = Get-Content $TemplateCodeowners -Raw
                Add-Content -Path $TargetCodeowners -Value "`n`n$CoContent"
                Write-Host "  [+] Regras de governanca adicionadas a $TargetCodeowners" -ForegroundColor Green
            } elseif ($ExistingCodeowners -notmatch "github-action-") {
                Add-Content -Path $TargetCodeowners -Value "`n/.github/workflows/github-action-*.yml    @globo-agentic-lab"
                Write-Host "  [+] Regra de protecao de workflows adicionada a $TargetCodeowners" -ForegroundColor Green
            }
        }
    }

    # Instalar workflows de CI (Linter + Triade de Reviewers) em .github/workflows/
    $TemplatesCiDir = Join-Path $TempDir "templates\ci"
    $TargetWorkflowsDir = Join-Path $GithubDir "workflows"
    if (Test-Path $TemplatesCiDir) {
        if (-not (Test-Path $TargetWorkflowsDir)) {
            New-Item -ItemType Directory -Path $TargetWorkflowsDir -Force | Out-Null
        }
        Get-ChildItem -Path $TemplatesCiDir -Filter "github-action-*.yml" -File | ForEach-Object {
            Copy-Item -Path $_.FullName -Destination (Join-Path $TargetWorkflowsDir $_.Name) -Force
        }
        Write-Host "  [+] Workflows de CI sincronizados em: $TargetWorkflowsDir" -ForegroundColor Green
    }

    # Obter versao real e commit hash do clone temporario
    $ResolvedVersion = "latest"
    $VersionFile = Join-Path $TempDir "VERSION"
    if (Test-Path $VersionFile) {
        $ResolvedVersion = (Get-Content $VersionFile -Raw).Trim()
    }
    $NewCommit = "unknown"
    try {
        $NewCommit = (git -C $TempDir rev-parse HEAD 2>$null)
    } catch {}

    # Atualizar lockfile
    $NewLock = @{
        version = if ($Version) { $Version } else { $ResolvedVersion }
        commit_hash = $NewCommit
        source = $Source
        installed_at = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
        managed_dirs = $ManagedDirs
        managed_files = $ManagedFiles
    } | ConvertTo-Json -Depth 3

    [System.IO.File]::WriteAllText($LockPath, $NewLock, $Utf8NoBom)
    Write-Host "  [+] Lockfile atualizado: $LockPath (v$ResolvedVersion)" -ForegroundColor Green

    Write-Host "`n[SUCESSO] Padroes atualizados com sucesso em $ResolvedTarget!" -ForegroundColor Green
    Write-Host "Overlay (.ai-standards.local/) preservado intacto."
}
finally {
    if (Test-Path $TempDir) {
        Remove-Item -Recurse -Force $TempDir -ErrorAction SilentlyContinue
    }
}
