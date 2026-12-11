<#
.SYNOPSIS
    Dispara a atualizacao do globo-agentic-framework em lote para projetos selecionados.

.DESCRIPTION
    Em conformidade com DEC-043 e DEC-044:
    - Escaneia diretorios irmaos procurando por projetos consumidores (.ai-standards).
    - Permite selecao interativa (GUI ou console) ou via parametro -Projects.
    - Aplica salvaguardas mecanicas de branch hygiene (DEC-043):
        * Valida se working tree esta limpo.
        * Retorna a branch base (padrao: main) e atualiza com git pull.
        * Cria branch isolada chore/update-governance-<version>.
    - Executa a sincronizacao oficial de standards (ai_standards.py update / update-standards.ps1).
    - Opcionalmente abre Pull Request deterministica (via create_pr.py ou gh pr create).

.PARAMETER Projects
    Nomes dos diretorios dos projetos a atualizar (separados por virgula). Se omitido, abre selecao.

.PARAMETER TargetVersion
    Versao ou tag alvo (ex: "latest", "0.5.1"). Padrao: versao atual da matriz.

.PARAMETER BaseBranch
    Branch de referencia onde a chore deve ser baseada (padrao: "main").

.PARAMETER CreatePR
    Se presente, commita as alteracoes, envia a branch ao remoto e abre Pull Request.

.PARAMETER Gui
    Se presente, abre janela de selecao grafica (Out-GridView). Por padrao, o menu interativo e exibido diretamente no console.

.PARAMETER Force
    Pula o pedido de confirmacao interativa antes de iniciar a execucao.

.PARAMETER DryRun
    Se presente, apenas simula e exibe o diagnostico dos projetos sem modificar nada.

.EXAMPLE
    .\scripts\batch-update.ps1
    .\scripts\batch-update.ps1 -Projects "atlas,backlog-ranking"
    .\scripts\batch-update.ps1 -Projects "atlas" -CreatePR
    .\scripts\batch-update.ps1 -DryRun -Projects "atlas"
#>

[CmdletBinding()]
param (
    [Parameter(Mandatory=$false)]
    [string[]]$Projects = @(),

    [Parameter(Mandatory=$false)]
    [string]$TargetVersion = "",

    [Parameter(Mandatory=$false)]
    [string]$BaseBranch = "main",

    [Parameter(Mandatory=$false)]
    [switch]$CreatePR,

    [Parameter(Mandatory=$false)]
    [switch]$Gui,

    [Parameter(Mandatory=$false)]
    [switch]$Force,

    [Parameter(Mandatory=$false)]
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

$FrameworkRoot = (Split-Path $PSScriptRoot -Parent)
$ParentDir = Split-Path $FrameworkRoot -Parent
$FrameworkName = Split-Path $FrameworkRoot -Leaf

# Obter versao e commit atual da matriz
$FrameworkVersion = "latest"
$VersionFile = Join-Path $FrameworkRoot "VERSION"
if (Test-Path $VersionFile) {
    $FrameworkVersion = (Get-Content $VersionFile -Raw).Trim()
}
$FrameworkCommit = "unknown"
try {
    $FrameworkCommit = (git -C $FrameworkRoot rev-parse --short HEAD 2>$null)
} catch {}

if (-not $TargetVersion) {
    $TargetVersion = "latest"
}

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  GLOBO AGENTIC FRAMEWORK - ATUALIZACAO SELETIVA EM LOTE  " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Matriz:       $FrameworkName ($FrameworkRoot)"
Write-Host "Versao Atual: v$FrameworkVersion ($FrameworkCommit)"
Write-Host "Alvo Desejado: $(if ($TargetVersion -eq 'latest') { "(latest/head -> v$FrameworkVersion)" } else { $TargetVersion })"
Write-Host "Modo:         $(if ($DryRun) { '[DRY-RUN - Apenas Diagnostico]' } else { '[EXECUCAO REAL]' })"
Write-Host "----------------------------------------------------------`n"

# 1. Escanear projetos irmaos
Write-Host "[1/4] Identificando projetos consumidores em $ParentDir..." -ForegroundColor Yellow

$CandidateProjects = @()
Get-ChildItem -Directory -Path $ParentDir | Where-Object { $_.Name -ne $FrameworkName } | ForEach-Object {
    $projPath = $_.FullName
    $hasAiStandards = Test-Path (Join-Path $projPath ".ai-standards")
    $hasGit = Test-Path (Join-Path $projPath ".git")

    if ($hasAiStandards) {
        $lockFile = Join-Path $projPath ".ai-standards.lock"
        $currentVer = "-"
        $installedVer = "-"
        $lockCommit = "-"

        $vFile = Join-Path $projPath ".ai-standards\VERSION"
        if (Test-Path $vFile) {
            $currentVer = (Get-Content $vFile -Raw).Trim()
        }

        if (Test-Path $lockFile) {
            try {
                $lock = Get-Content $lockFile -Raw | ConvertFrom-Json
                $installedVer = $lock.version
                if ($lock.commit_hash) {
                    $lockCommit = $lock.commit_hash.Substring(0, [Math]::Min(7, $lock.commit_hash.Length))
                }
            } catch {}
        }

        $branch = if ($hasGit) { (git -C $projPath rev-parse --abbrev-ref HEAD 2>$null) } else { "-" }
        $dirty = if ($hasGit) { (git -C $projPath status --porcelain 2>$null | Measure-Object).Count } else { 0 }

        $status = "Atualizado"
        if ($currentVer -ne $FrameworkVersion) {
            $status = "Versao Desatualizada (v$currentVer -> v$FrameworkVersion)"
        } elseif ($lockCommit -ne "-" -and $lockCommit -ne $FrameworkCommit) {
            $status = "Commits Pendentes ($lockCommit -> $FrameworkCommit)"
        } elseif ($dirty -gt 0) {
            $status = "Atencao: Working Tree Sujo"
        }

        $CandidateProjects += [PSCustomObject]@{
            Name        = $_.Name
            Path        = $projPath
            HasGit      = $hasGit
            Version     = $currentVer
            LockCommit  = $lockCommit
            Branch      = $branch
            DirtyCount  = $dirty
            Status      = $status
        }
    }
}

if ($CandidateProjects.Count -eq 0) {
    Write-Host "[!] Nenhum projeto consumidor com .ai-standards/ encontrado em $ParentDir." -ForegroundColor Yellow
    exit 0
}

# 2. Selecao dos Projetos Alvos
$SelectedProjects = @()

if ($Projects.Count -gt 0) {
    # Normalizar lista se veio como string separada por virgula
    $Expanded = @()
    foreach ($p in $Projects) {
        if ($p -match ",") {
            $Expanded += ($p -split "," | ForEach-Object { $_.Trim() })
        } else {
            $Expanded += $p.Trim()
        }
    }
    foreach ($p in $Expanded) {
        $match = $CandidateProjects | Where-Object { $_.Name -eq $p }
        if ($match) {
            $SelectedProjects += $match
        } else {
            Write-Warning "Projeto informado '$p' nao encontrado ou nao utiliza .ai-standards."
        }
    }
} else {
    # Modo interativo: tentar Out-GridView se disponivel, senao menu de terminal
    $UseGridView = $false
    if ($Gui) {
        try {
            if (Get-Command Out-GridView -ErrorAction SilentlyContinue) {
                $UseGridView = $true
            }
        } catch {}
    }

    if ($UseGridView) {
        Write-Host "Abrindo janela de selecao grafica (Out-GridView)... Selecione os projetos e clique em OK." -ForegroundColor Cyan
        $SelectedProjects = $CandidateProjects | Out-GridView -Title "Selecione os projetos para atualizar com o framework v$FrameworkVersion" -OutputMode Multiple
    }

    if (-not $SelectedProjects -or $SelectedProjects.Count -eq 0) {
        # Fallback para selecao via console interativo
        Write-Host "`nProjetos encontrados:" -ForegroundColor Cyan
        for ($i = 0; $i -lt $CandidateProjects.Count; $i++) {
            $item = $CandidateProjects[$i]
            $alert = if ($item.DirtyCount -gt 0) { " [DIRTY: $($item.DirtyCount) alteracoes]" } else { "" }
            Write-Host (" [{0}] {1} (v{2} | commit: {3} | branch: {4}){5} - {6}" -f ($i+1), $item.Name, $item.Version, $item.LockCommit, $item.Branch, $alert, $item.Status)
        }
        Write-Host " [A] Todos os projetos"
        Write-Host " [Q] Cancelar"

        $choice = Read-Host "`nDigite os numeros desejados separados por virgula (ex: 1,3), 'A' para todos ou 'Q' para sair"
        if ($choice -match "^[Qq]") {
            Write-Host "Operacao cancelada pelo usuario." -ForegroundColor Yellow
            exit 0
        } elseif ($choice -match "^[Aa]") {
            $SelectedProjects = $CandidateProjects
        } else {
            $indexes = $choice -split "," | ForEach-Object { $_.Trim() }
            foreach ($idx in $indexes) {
                if ($idx -match "^\d+$") {
                    $intIdx = [int]$idx - 1
                    if ($intIdx -ge 0 -and $intIdx -lt $CandidateProjects.Count) {
                        $SelectedProjects += $CandidateProjects[$intIdx]
                    }
                }
            }
        }
    }
}

if (-not $SelectedProjects -or $SelectedProjects.Count -eq 0) {
    Write-Host "[!] Nenhum projeto valido selecionado para atualizacao." -ForegroundColor Yellow
    exit 0
}

Write-Host "`n[2/4] Projetos Alvos Selecionados:" -ForegroundColor Green
$SelectedProjects | Format-Table -Property Name, Version, LockCommit, Branch, DirtyCount, Status -AutoSize

if ($DryRun) {
    Write-Host "`n[DRY-RUN] Diagnostico concluido. Nenhuma alteracao realizada nos repositorios." -ForegroundColor Cyan
    Write-Host "Para executar efetivamente, remova a flag -DryRun." -ForegroundColor Cyan
    exit 0
}

if (-not $Force) {
    $Confirm = Read-Host "`nDeseja prosseguir com a atualizacao destes $($SelectedProjects.Count) projeto(s)? (s/N)"
    if ($Confirm -notmatch "^[sSyY]") {
        Write-Host "Operacao cancelada." -ForegroundColor Yellow
        exit 0
    }
}

# 3. Execucao nos projetos selecionados
Write-Host "`n[3/4] Iniciando atualizacao sequencial..." -ForegroundColor Cyan

$Results = @()
$ScriptUpdater = Join-Path $PSScriptRoot "update-standards.ps1"
$PyUpdater = Join-Path $PSScriptRoot "ai_standards.py"
$CreatePrScript = Join-Path $PSScriptRoot "create_pr.py"

foreach ($proj in $SelectedProjects) {
    Write-Host "`n==========================================================" -ForegroundColor DarkCyan
    Write-Host "Processando: $($proj.Name)" -ForegroundColor Cyan
    Write-Host "Caminho:     $($proj.Path)" -ForegroundColor DarkGray
    Write-Host "==========================================================" -ForegroundColor DarkCyan

    $pDir = $proj.Path
    $projResult = [PSCustomObject]@{
        Name    = $proj.Name
        Success = $false
        Message = ""
    }

    try {
        # Validacao de Git e Branch Hygiene (DEC-043)
        if ($proj.HasGit) {
            # 1. Verificar dirty files
            $statusOut = cmd /c "git -C ""$pDir"" status --porcelain 2>&1"
            if ($statusOut) {
                $dirtyCount = ($statusOut | Measure-Object).Count
                Write-Warning "PULANDO $($proj.Name): Repositorio possui $dirtyCount arquivos nao commitados. Limpe ou comite antes de atualizar."
                $projResult.Message = "Abortado: working tree sujo ($dirtyCount arquivos)"
                $Results += $projResult
                continue
            }

            # 2. Mudar para branch base e atualizar
            Write-Host "-> Mudando para branch '$BaseBranch' e sincronizando com origin..." -ForegroundColor DarkGray
            $currentBranch = (cmd /c "git -C ""$pDir"" rev-parse --abbrev-ref HEAD 2>&1").Trim()
            if ($currentBranch -ne $BaseBranch) {
                cmd /c "git -C ""$pDir"" checkout $BaseBranch 2>&1" | Out-Null
            }
            cmd /c "git -C ""$pDir"" pull origin $BaseBranch 2>&1" | Out-Null

            # 3. Criar branch dedicada chore/
            $choreBranch = "chore/update-governance-v$FrameworkVersion"
            Write-Host "-> Criando/alternando para branch '$choreBranch'..." -ForegroundColor DarkGray
            cmd /c "git -C ""$pDir"" checkout -B $choreBranch 2>&1" | Out-Null
        }

        # Executar atualizacao de standards
        Write-Host "-> Executando sincronizacao de padroes..." -ForegroundColor DarkCyan
        $cliSuccess = $false

        $updateArgs = @()
        if ($TargetVersion -and $TargetVersion -ne "latest") {
            $updateArgs += @("--version", $TargetVersion)
        }

        if (Test-Path $PyUpdater) {
            $pyArgs = @($PyUpdater, "update", $pDir) + $updateArgs
            & python $pyArgs
            if ($LASTEXITCODE -eq 0) { $cliSuccess = $true }
        }

        if (-not $cliSuccess -and (Test-Path $ScriptUpdater)) {
            Write-Host "-> Executando fallback via update-standards.ps1..." -ForegroundColor DarkCyan
            $psParams = @{ TargetProject = $pDir }
            if ($TargetVersion -and $TargetVersion -ne "latest") {
                $psParams["Version"] = $TargetVersion
            }
            & $ScriptUpdater @psParams
            if ($LASTEXITCODE -eq 0) { $cliSuccess = $true }
        }

        if (-not $cliSuccess) {
            throw "Falha ao rodar atualizador de padroes em $($proj.Name)."
        }

        # Se Git habilitado, verificar se houve mudancas reais
        if ($proj.HasGit) {
            $changedFiles = (git -C $pDir status --porcelain 2>$null | Measure-Object).Count
            if ($changedFiles -eq 0) {
                Write-Host "-> Nenhuma alteracao pendente (projeto ja estava 100% atualizado)." -ForegroundColor Green
                $projResult.Success = $true
                $projResult.Message = "Sem alteracoes (ja sincronizado)"
                $Results += $projResult
                continue
            }

            Write-Host "-> $changedFiles arquivo(s) atualizados com sucesso." -ForegroundColor Green

            if ($CreatePR) {
                Write-Host "-> Efetuando commit e criando Pull Request..." -ForegroundColor DarkCyan
                git -C $pDir add .
                $commitMsg = "chore(governance): update ai-standards to v$TargetVersion"
                git -C $pDir commit -m $commitMsg

                git -C $pDir push -u origin $choreBranch --force

                # Abrir PR via create_pr.py ou gh cli
                $prTitle = "chore(governance): update ai-standards to v$TargetVersion"
                $prBody = @"
## Sincronização de Governança
Atualização automática dos padrões normativos do `globo-agentic-framework` para a versão **v$TargetVersion** ($FrameworkCommit).

- Cache `.ai-standards/` atualizado;
- Marcadores gerenciados em `AGENTS.md` sincronizados cirurgicamente;
- Overlay local `.ai-standards.local/` preservado;
- Em conformidade com DEC-043 e DEC-044.
"@
                if (Test-Path $CreatePrScript) {
                    & python $CreatePrScript --title $prTitle --body $prBody
                } elseif (Get-Command gh -ErrorAction SilentlyContinue) {
                    gh pr create --repo (git -C $pDir remote get-url origin) --base $BaseBranch --head $choreBranch --title $prTitle --body $prBody
                }

                $projResult.Message = "Atualizado e PR despachada"
            } else {
                $projResult.Message = "Atualizado localmente na branch $choreBranch"
            }
        } else {
            $projResult.Message = "Atualizado (sem controle Git)"
        }

        $projResult.Success = $true
    } catch {
        Write-Host "[-] ERRO ao processar $($proj.Name): $_" -ForegroundColor Red
        $projResult.Message = "Erro: $_"
    }

    $Results += $projResult
}

# 4. Sumario Final
Write-Host "`n==========================================================" -ForegroundColor Cyan
Write-Host "                   SUMARIO DA EXECUCAO                    " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
$Results | Format-Table -Property Name, Success, Message -AutoSize
