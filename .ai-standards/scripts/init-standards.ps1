param (
    [Parameter(Mandatory=$true, Position=0)]
    [string]$TargetProject,

    [Parameter(Mandatory=$false)]
    [string]$Version = "",

    [Parameter(Mandatory=$false)]
    [string]$Source = ""
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $TargetProject)) {
    New-Item -ItemType Directory -Path $TargetProject -Force | Out-Null
}
$ResolvedTarget = (Resolve-Path $TargetProject).Path
$CacheDir = Join-Path $ResolvedTarget ".ai-standards"
$LockPath = Join-Path $ResolvedTarget ".ai-standards.lock"
$OverlayDir = Join-Path $ResolvedTarget ".ai-standards.local"
$TargetAgents = Join-Path $ResolvedTarget "AGENTS.md"

# Identificar a raiz do framework a partir deste script
$FrameworkRoot = (Resolve-Path (Split-Path $PSScriptRoot -Parent)).Path
$CliScript = Join-Path $PSScriptRoot "ai_standards.py"

# 1. Tentar executar via CLI Python se disponivel
$PythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) { $PythonCmd = "python" }
elseif (Get-Command py -ErrorAction SilentlyContinue) { $PythonCmd = "py" }
elseif (Get-Command python3 -ErrorAction SilentlyContinue) { $PythonCmd = "python3" }

if ($PythonCmd -and (Test-Path $CliScript)) {
    Write-Host "[AI Standards] Inicializando via CLI Python ($PythonCmd)..." -ForegroundColor Cyan
    $ArgsList = @($CliScript, "init", $ResolvedTarget)
    if ($Source) { $ArgsList += @("--source", $Source) }
    if ($Version) { $ArgsList += @("--version", $Version) }

    & $PythonCmd $ArgsList
    if ($LASTEXITCODE -eq 0) {
        exit 0
    }
    Write-Warning "Falha na execucao do Python. Tentando fallback nativo em PowerShell..."
}

# 2. Execucao nativa em PowerShell
Write-Host "[AI Standards] Inicializando framework via motor nativo PowerShell..." -ForegroundColor Cyan

# Determinar fonte (prioriza repositorio Git remoto para portabilidade entre maquinas)
if (-not $Source) {
    if ($env:AI_STANDARDS_REPO_URL) {
        $Source = $env:AI_STANDARDS_REPO_URL
    } else {
        $Source = "https://github.com/globo-agentic-lab/globo-agentic-framework.git"
    }
}

Write-Host "Destino: $ResolvedTarget"
Write-Host "Fonte:   $Source"
Write-Host "Versao:  $(if ($Version) { $Version } else { '(default/head)' })"

$TempDir = $null
$SrcRoot = $null

try {
    # Se a fonte for uma pasta local existente contendo governance/
    if ((Test-Path $Source) -and (Test-Path (Join-Path $Source "governance"))) {
        $SrcRoot = (Resolve-Path $Source).Path
    } else {
        # Clonar fonte remota em diretorio temporario
        $TempDir = Join-Path $env:TEMP ("ai_standards_init_" + [guid]::NewGuid().ToString().Substring(0,8))
        $CloneArgs = @("clone", "--depth", "1")
        if ($Version -and $Version -ne "latest") { $CloneArgs += @("--branch", $Version) }
        $CloneArgs += @($Source, $TempDir)

        Write-Host "Clonando padroes do repositorio remoto..."
        & git $CloneArgs
        if ($LASTEXITCODE -ne 0) {
            throw "Falha ao clonar repositorio a partir de $Source."
        }
        $SrcRoot = $TempDir
    }

    # Criar cache .ai-standards
    if (-not (Test-Path $CacheDir)) {
        New-Item -ItemType Directory -Path $CacheDir -Force | Out-Null
    }

    # Copiar diretorios canonicos (excluindo stubs 'status: planned')
    $ManagedDirs = @("architecture", "design-system", "development", "devops", "documentation", "governance", "product", "security", "templates", "scripts", "schemas")
    foreach ($Dir in $ManagedDirs) {
        $SrcDir = Join-Path $SrcRoot $Dir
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

    # Copiar arquivos canonicos
    $ManagedFiles = @("MATURITY.md", "VERSION")
    foreach ($File in $ManagedFiles) {
        $SrcFile = Join-Path $SrcRoot $File
        $DestFile = Join-Path $CacheDir $File
        if (Test-Path $SrcFile) {
            Copy-Item -Path $SrcFile -Destination $DestFile -Force
        }
    }

    $Utf8NoBom = New-Object System.Text.UTF8Encoding($false)

    # Criar ou atualizar cirurgicamente AGENTS.md no destino
    $TemplateAgents = Join-Path $SrcRoot "templates\project\AGENTS.md"
    $BeginMarker = "<!-- BEGIN MANAGED: ai-standards -->"
    $EndMarker = "<!-- END MANAGED: ai-standards -->"
    if (Test-Path $TemplateAgents) {
        if (-not (Test-Path $TargetAgents)) {
            Copy-Item -Path $TemplateAgents -Destination $TargetAgents -Force
            Write-Host "  [+] Criado manifesto: $TargetAgents" -ForegroundColor Green
        } else {
            $TemplateContent = [System.IO.File]::ReadAllText($TemplateAgents, $Utf8NoBom).TrimStart([char]0xFEFF)
            $ExistingContent = [System.IO.File]::ReadAllText($TargetAgents, $Utf8NoBom).TrimStart([char]0xFEFF)
            if ($ExistingContent.Contains($BeginMarker) -and $ExistingContent.Contains($EndMarker) -and $TemplateContent.Contains($BeginMarker) -and $TemplateContent.Contains($EndMarker)) {
                $ManagedPattern = [regex]::Escape($BeginMarker) + "(?s).*?" + [regex]::Escape($EndMarker)
                $NewBlock = [regex]::Match($TemplateContent, $ManagedPattern).Value
                $Updated = [regex]::Replace($ExistingContent, $ManagedPattern, $NewBlock)
                [System.IO.File]::WriteAllText($TargetAgents, $Updated, $Utf8NoBom)
                Write-Host "  [+] Bloco gerenciado em AGENTS.md atualizado (customizacoes locais preservadas)" -ForegroundColor Green
            } else {
                Write-Host "  [*] AGENTS.md ja existe no destino (mantido intacto)" -ForegroundColor Yellow
            }
        }
    }

    # Criar/atualizar CODEOWNERS na pasta .github
    $GithubDir = Join-Path $ResolvedTarget ".github"
    if (-not (Test-Path $GithubDir)) {
        New-Item -ItemType Directory -Path $GithubDir -Force | Out-Null
    }

    $TemplateCodeowners = Join-Path $SrcRoot "templates\project\CODEOWNERS"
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
    $TemplatesCiDir = Join-Path $SrcRoot "templates\ci"
    $TargetWorkflowsDir = Join-Path $GithubDir "workflows"
    if (Test-Path $TemplatesCiDir) {
        if (-not (Test-Path $TargetWorkflowsDir)) {
            New-Item -ItemType Directory -Path $TargetWorkflowsDir -Force | Out-Null
        }
        Get-ChildItem -Path $TemplatesCiDir -Filter "github-action-*.yml" -File | ForEach-Object {
            Copy-Item -Path $_.FullName -Destination (Join-Path $TargetWorkflowsDir $_.Name) -Force
        }
        Write-Host "  [+] Workflows de CI instalados em: $TargetWorkflowsDir" -ForegroundColor Green
    }

    # Criar overlay .ai-standards.local/
    if (-not (Test-Path $OverlayDir)) {
        New-Item -ItemType Directory -Path $OverlayDir -Force | Out-Null
        $ReadmeContent = @"
# Local AI Standards Overlay

Este diretório é reservado para customizações, regras de negócio locais,
templates específicos ou exceções do projeto consumidor.

Arquivos e subdiretórios criados aqui:
- NUNCA são sobrescritos ou apagados durante execuções de update.
- Possuem precedência local sobre os padrões genéricos vendorados em `.ai-standards/`.
"@
        [System.IO.File]::WriteAllText((Join-Path $OverlayDir "README.md"), $ReadmeContent, $Utf8NoBom)
        Write-Host "  [+] Criado overlay local: $OverlayDir" -ForegroundColor Green
    }

    # Obter versao e commit hash
    $ResolvedVersion = "latest"
    $CommitHash = "unknown"
    $VersionFile = Join-Path $SrcRoot "VERSION"
    if (Test-Path $VersionFile) {
        $ResolvedVersion = (Get-Content $VersionFile -Raw).Trim()
    }
    try {
        $CommitHash = (git -C $SrcRoot rev-parse HEAD 2>$null)
    } catch {}

    # Gerar lockfile
    $LockData = @{
        version = if ($Version) { $Version } else { $ResolvedVersion }
        commit_hash = $CommitHash
        source = $Source
        installed_at = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
        managed_dirs = $ManagedDirs
        managed_files = $ManagedFiles
    } | ConvertTo-Json -Depth 3

    [System.IO.File]::WriteAllText($LockPath, $LockData, $Utf8NoBom)
    Write-Host "  [+] Gerado lockfile: $LockPath" -ForegroundColor Green

    Write-Host "`n[SUCESSO] Globo Agentic Framework instalado com sucesso em $ResolvedTarget!" -ForegroundColor Green
    Write-Host "  - Cache Normativo: .ai-standards/"
    Write-Host "  - Manifesto IA:    AGENTS.md"
    Write-Host "  - Lockfile:        .ai-standards.lock (v$ResolvedVersion)"
    Write-Host "  - Overlay Local:   .ai-standards.local/`n"
}
finally {
    if ($TempDir -and (Test-Path $TempDir)) {
        Remove-Item -Recurse -Force $TempDir -ErrorAction SilentlyContinue
    }
}
