# DisplayDeck - Antigravity usage component (MIT License, ailora will)
# https://github.com/willailora/DisplayDeck/tree/main/displaydeck-usage/Antigravity
#
# Runs Antigravity CLI (agy) in headless mode once and hands the usage limits to DisplayDeck:
#   agy -p /usage --output-format json
# Only the limits (id, remaining fraction, reset time, disabled) are written to
#   %USERPROFILE%\.displaydeck\antigravity-cli-usage.json
# install.ps1 registers a scheduled task that runs this file every N minutes (5 or more).
#
# Antigravity CLI（agy）をヘッドレスモードで 1 回動かし、使用枠だけを DisplayDeck に渡す。
# 書くのは枠ごとの残りの割合・リセットの時刻だけ（メールアドレスなどは書かない）。
param(
    [int]$Minutes = 0,       # the interval the task uses (only written to the file for DisplayDeck to show)
    [string]$AgyPath = '',   # for testing: another agy
    [string]$OutFile = ''    # for testing: another output file
)

$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:USERPROFILE '.displaydeck'
if ($OutFile -eq '') { $OutFile = Join-Path $dir 'antigravity-cli-usage.json' }
$runLog = Join-Path (Join-Path $dir 'antigravity') 'last-run.txt'

function Write-RunLog([string]$text) {
    try {
        $folder = Split-Path -Parent $runLog
        if (-not (Test-Path -LiteralPath $folder)) { New-Item -ItemType Directory -Force -Path $folder | Out-Null }
        [IO.File]::WriteAllText($runLog, (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') + '  ' + $text + "`r`n", (New-Object Text.UTF8Encoding $false))
    } catch { }
}

try {
    # Do nothing while DisplayDeck is not running (also after DisplayDeck is removed).
    if ($AgyPath -eq '' -and -not (Get-Process -Name DisplayDeck -ErrorAction SilentlyContinue)) {
        Write-RunLog 'skipped: DisplayDeck is not running'
        exit 0
    }

    $agy = $AgyPath
    if ($agy -eq '') {
        $agy = Join-Path $env:LOCALAPPDATA 'agy\bin\agy.exe'
        if (-not (Test-Path -LiteralPath $agy)) {
            $cmd = Get-Command agy.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($cmd) { $agy = $cmd.Source } else { Write-RunLog 'agy.exe not found'; exit 0 }
        }
    }
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }

    $psi = New-Object Diagnostics.ProcessStartInfo
    $psi.FileName = $agy
    $psi.Arguments = '-p /usage --output-format json'
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = New-Object Text.UTF8Encoding $false
    $psi.WorkingDirectory = $dir
    # agy starts its own updater in the background each time it runs; turn that off for this run only
    # (your agy in a terminal keeps updating itself as usual).
    $psi.EnvironmentVariables['AGY_CLI_DISABLE_AUTO_UPDATE'] = 'true'

    $p = [Diagnostics.Process]::Start($psi)
    $outTask = $p.StandardOutput.ReadToEndAsync()
    $errTask = $p.StandardError.ReadToEndAsync()
    $watch = [Diagnostics.Stopwatch]::StartNew()
    if (-not $p.WaitForExit(60000)) {
        & taskkill.exe /PID $p.Id /T /F 2>&1 | Out-Null
        Write-RunLog 'agy did not finish in 60 seconds'
        exit 0
    }
    # A process started by agy may keep its output open after agy itself has ended: do not wait for that forever.
    $left = [Math]::Max(1000, 60000 - [int]$watch.ElapsedMilliseconds)
    if (-not [Threading.Tasks.Task]::WaitAll([Threading.Tasks.Task[]]@($outTask, $errTask), $left)) {
        Write-RunLog 'the output of agy did not end in 60 seconds'
        exit 0
    }
    $text = $outTask.Result
    if ($p.ExitCode -ne 0) {
        $err = ($errTask.Result -replace '\s+', ' ').Trim()
        if ($err.Length -gt 300) { $err = $err.Substring(0, 300) }
        Write-RunLog ('agy exit code ' + $p.ExitCode + ': ' + $err)
        exit 0
    }

    $j = $text | ConvertFrom-Json
    # Before Antigravity CLI 1.1.11, agy -p "/usage" was sent to the agent as an ordinary prompt and used your quota.
    # Such an answer has "response" instead of "command": stop the task after this one run.
    if ($null -eq $j.command -and $null -ne $j.response) {
        if ($AgyPath -eq '') { Disable-ScheduledTask -TaskName 'DisplayDeck Antigravity usage' -ErrorAction SilentlyContinue | Out-Null }
        Write-RunLog 'stopped: this agy is too old (Antigravity CLI 1.1.11 or later is needed; older versions send /usage to the model). The task was turned off. Update agy (agy update) and run install.cmd again.'
        exit 0
    }
    if ($j.status -ne 'SUCCESS') { Write-RunLog ('agy status: ' + $j.status); exit 0 }

    $buckets = New-Object Collections.ArrayList
    foreach ($g in @($j.command.data.groups)) {
        foreach ($b in @($g.buckets)) {
            if ($null -eq $b -or -not ($b.id -is [string]) -or $b.id -notmatch '^[A-Za-z0-9._-]{1,60}$') { continue }
            $o = [ordered]@{ id = $b.id }
            if ($null -ne $b.remaining_fraction) { $o.remaining_fraction = [double]$b.remaining_fraction }
            elseif ($null -ne $b.remaining_amount) { $o.remaining_amount = [double]$b.remaining_amount }
            else { continue }
            if ($b.reset_time -is [datetime]) { $o.reset_time = $b.reset_time.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ') }
            elseif ($b.reset_time -is [string]) { $o.reset_time = $b.reset_time }
            if ($b.disabled -eq $true) { $o.disabled = $true }
            [void]$buckets.Add((New-Object psobject -Property $o))
        }
    }
    if ($buckets.Count -eq 0) { Write-RunLog 'no limits in the output of agy'; exit 0 }

    $now = [DateTimeOffset]::UtcNow
    $result = [ordered]@{
        status = 'SUCCESS'
        source = 'displaydeck-usage/Antigravity'
        fetched_at = [math]::Round($now.ToUnixTimeMilliseconds() / 1000.0, 3)
        interval_minutes = $Minutes
        command = @{ data = @{ groups = @(@{ buckets = $buckets.ToArray() }) } }
    }
    $json = ConvertTo-Json -InputObject $result -Depth 8 -Compress

    # Write a new file and swap it in (DisplayDeck never reads a half-written file).
    $tmp = $OutFile + '.tmp'
    [IO.File]::WriteAllText($tmp, $json, (New-Object Text.UTF8Encoding $false))
    if (Test-Path -LiteralPath $OutFile) { [IO.File]::Replace($tmp, $OutFile, [NullString]::Value) } else { [IO.File]::Move($tmp, $OutFile) }
    Write-RunLog ('ok: ' + $buckets.Count + ' limits')
} catch {
    Write-RunLog ('error: ' + $_.Exception.Message)
    try { if ($tmp -and (Test-Path -LiteralPath $tmp)) { Remove-Item -LiteralPath $tmp -Force } } catch { }
}
exit 0
