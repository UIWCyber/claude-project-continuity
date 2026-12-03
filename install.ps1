# Install the handoff and project-init skills into Claude Code's personal skills folder on Windows.
#
# Usage, from the folder this file is in:
#   powershell -ExecutionPolicy Bypass -File .\install.ps1          # copy the skills
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 -Link    # link them, so `git pull` updates them
#
# -Link makes directory junctions, which need no administrator rights or Developer Mode.
# Set CLAUDE_SKILLS_DIR to install somewhere other than %USERPROFILE%\.claude\skills.
param([switch]$Link)
$ErrorActionPreference = 'Stop'

$src = Join-Path $PSScriptRoot 'skills'
if ($env:CLAUDE_SKILLS_DIR) { $dest = $env:CLAUDE_SKILLS_DIR }
else { $dest = Join-Path $env:USERPROFILE '.claude\skills' }
# Backups go beside the skills folder, not inside it: Claude would load a copy inside it as a
# second skill.
$backups = Join-Path (Split-Path $dest -Parent) 'skills-backup'
New-Item -ItemType Directory -Force -Path $dest | Out-Null

foreach ($name in @('handoff', 'project-init')) {
    $target = Join-Path $dest $name
    $item = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
    if ($item) {
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            # An old link or junction: remove only the link, never what it points to.
            [IO.Directory]::Delete($target)
        } else {
            New-Item -ItemType Directory -Force -Path $backups | Out-Null
            $backup = Join-Path $backups ("$name-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
            Move-Item -LiteralPath $target -Destination $backup
            Write-Output "kept your existing $name as $backup"
        }
    }
    if ($Link) {
        New-Item -ItemType Junction -Path $target -Target (Join-Path $src $name) | Out-Null
        $how = 'junction'
    } else {
        Copy-Item -Recurse -LiteralPath (Join-Path $src $name) -Destination $target
        $how = 'copy'
    }
    Write-Output "installed $name -> $target ($how)"
}

Write-Output ''
Write-Output 'Next:'
Write-Output '  1. Add snippets\CLAUDE-global.md to %USERPROFILE%\.claude\CLAUDE.md so every session follows the convention.'
Write-Output '  2. Start a new Claude Code session, then run /project-init in a project folder.'
