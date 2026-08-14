#Requires -Version 5.1

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Installs the skill pack for Claude Code, Codex CLI, Google Antigravity,
# OpenCode, GitHub Copilot, and Cursor. Tools that read the ~/.agents/skills
# interop path (Amp, Cline, and a growing list) are covered automatically.
#
# Default: creates directory links for each skill in the user-level skill
# directories, so editing the canonical copy updates every harness at once.
#
#   .\install.ps1              user-level directory links (recommended)
#   .\install.ps1 --copy       copy instead of linking
#   .\install.ps1 --project    install in the current project instead
#
# PowerShell-style -Copy, -Project, and -Help options are also accepted.

$Mode = "link"
$Scope = "user"

foreach ($Argument in $args) {
    switch ($Argument) {
        { $_ -in "--copy", "-Copy" } {
            $Mode = "copy"
            break
        }
        { $_ -in "--project", "-Project" } {
            $Scope = "project"
            break
        }
        { $_ -in "-h", "--help", "-Help" } {
            @"
Installs this repository's skills for supported coding agents.

  .\install.ps1              user-level directory links (recommended)
  .\install.ps1 --copy       copy instead of linking
  .\install.ps1 --project    install in the current project instead

PowerShell-style -Copy, -Project, and -Help options are also accepted.
"@
            exit 0
        }
        default {
            [Console]::Error.WriteLine("Unknown option: $Argument (try --help)")
            exit 1
        }
    }
}

$Source = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "skills")).Path

if ($Scope -eq "user") {
    $Targets = @(
        (Join-Path $HOME ".claude/skills")
        (Join-Path $HOME ".codex/skills")
        (Join-Path $HOME ".gemini/config/skills")
        (Join-Path $HOME ".gemini/skills")
        (Join-Path $HOME ".agents/skills")
        (Join-Path $HOME ".copilot/skills")
        (Join-Path $HOME ".cursor/skills")
    )
}
else {
    $Targets = @(
        ".claude/skills"
        ".codex/skills"
        ".agents/skills"
        ".github/skills"
    )
}

function Test-PathEntry {
    param(
        [Parameter(Mandatory = $true)]
        [string] $LiteralPath
    )

    if (Test-Path -LiteralPath $LiteralPath) {
        return $true
    }

    # Test-Path can report false for a broken symbolic link.
    $Parent = Split-Path -Parent $LiteralPath
    $Leaf = Split-Path -Leaf $LiteralPath
    $Entry = Get-ChildItem -LiteralPath $Parent -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -eq $Leaf } |
        Select-Object -First 1
    return $null -ne $Entry
}

$Installed = 0
$Skipped = 0
$Skills = Get-ChildItem -LiteralPath $Source -Directory | Sort-Object Name
$LinkItemType = if (
    [Environment]::OSVersion.Platform -eq [PlatformID]::Win32NT
) {
    # Junctions preserve live updates without requiring elevation on Windows.
    "Junction"
}
else {
    "SymbolicLink"
}


foreach ($Target in $Targets) {
    New-Item -ItemType Directory -Path $Target -Force | Out-Null

    foreach ($Skill in $Skills) {
        $Destination = Join-Path $Target $Skill.Name
        if (Test-PathEntry -LiteralPath $Destination) {
            Write-Output "skip  $Destination (already exists)"
            $Skipped += 1
            continue
        }

        if ($Mode -eq "link") {
            New-Item -ItemType $LinkItemType -Path $Destination -Target $Skill.FullName |
                Out-Null
            Write-Output "link  $Destination"
        }
        else {
            Copy-Item -LiteralPath $Skill.FullName -Destination $Destination -Recurse
            Write-Output "copy  $Destination"
        }
        $Installed += 1
    }
}

Write-Output ""
Write-Output "Installed $Installed, skipped $Skipped."
Write-Output "Start a fresh session in your agent so it rescans its skills."
Write-Output "If a harness in this list is one you don't use, delete its directory; nothing else depends on it."
