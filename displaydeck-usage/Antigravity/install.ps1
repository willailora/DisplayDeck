# DisplayDeck - Antigravity usage component: install (MIT License, ailora will)
# Registers a scheduled task that runs poll.ps1 every N minutes (N = 5 or more), without a window.
# Run it again to change the interval. uninstall.ps1 removes it.
#
# DisplayDeck の Antigravity の使用量の部品を入れる。poll.ps1 を N 分（5 以上）ごとに窓を出さずに動かすタスクを登録する。
# 間隔を変えるときは、もう一度これを動かす。外すときは uninstall.ps1。
param(
    [int]$Minutes = 0,       # every N minutes (5 or more). 0 = ask
    [switch]$AcceptRisk      # skip the question "Do you agree?"
)

$ErrorActionPreference = 'Stop'
$ja = (Get-UICulture).Name -like 'ja*'
function Say([string]$jaText, [string]$enText) { if ($ja) { Write-Host $jaText } else { Write-Host $enText } }

$taskName = 'DisplayDeck Antigravity usage'
$target = Join-Path (Join-Path $env:USERPROFILE '.displaydeck') 'antigravity'
$poll = Join-Path $target 'poll.ps1'
$runLog = Join-Path $target 'last-run.txt'

Say @'
DisplayDeck の Antigravity の使用量の部品（任意・自己責任）

- この PC の Antigravity CLI（agy）を、決めた分ごとに窓を出さずにヘッドレスモードで動かします
  （agy -p /usage --output-format json）。DisplayDeck が動いていないときは何もしません。
- 出力のうち使用枠（枠ごとの残りの割合とリセットの時刻）だけを
  %USERPROFILE%\.displaydeck\antigravity-cli-usage.json に書き、DisplayDeck がそれを読みます。
- /usage は CLI 自身が答えるので、モデルもトークンも使いません（Antigravity CLI 1.1.11 以降。それより前の agy では
  モデルに送られるので、そう見えたら 1 回でタスクを止めます）。agy は自分のログインで使用枠を取ります。
  この部品はログイン情報を読みません。agy の自動更新は、このときだけ止めます（ターミナルで使う agy はいつもどおり更新されます）。
- Antigravity の利用規約は、ご自身で確かめてください。この部品は Google のものではなく、
  agy の仕様が変わると動かなくなることがあります。使って起きたことについて、作者は責任を負いません。
'@ @'
DisplayDeck - Antigravity usage add-on (optional, use at your own risk)

- Runs Antigravity CLI (agy) on this PC in headless mode, without a window, every few minutes you choose
  (agy -p /usage --output-format json). It does nothing while DisplayDeck is not running.
- From the output, only the limits (remaining fraction and reset time of each) are written to
  %USERPROFILE%\.displaydeck\antigravity-cli-usage.json, which DisplayDeck reads.
- /usage is answered by the CLI itself, so no model and no tokens are used (Antigravity CLI 1.1.11 or later; older agy
  sends it to the model, and if that happens the task is turned off after that one run). agy gets the limits with
  its own sign-in; this add-on never reads your sign-in data. agy's auto-update is turned off for these runs only
  (your agy in a terminal keeps updating as usual).
- Please check the Antigravity terms yourself. This add-on is not made by Google and may stop working
  when agy changes. The author takes no responsibility for anything that happens from using it.
'@
Write-Host ''

if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'poll.ps1'))) {
    Say 'poll.ps1 が見つかりません。ダウンロードしたフォルダーのまま動かしてください。' 'poll.ps1 was not found. Run this from the downloaded folder.'
    exit 1
}

$agy = Join-Path $env:LOCALAPPDATA 'agy\bin\agy.exe'
if (-not (Test-Path -LiteralPath $agy)) {
    $cmd = Get-Command agy.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { $agy = $cmd.Source }
    else {
        Say 'Antigravity CLI（agy.exe）が見つかりません。Antigravity CLI を入れてログインしてから、もう一度動かしてください。' 'Antigravity CLI (agy.exe) was not found. Install Antigravity CLI, sign in, and run this again.'
        exit 1
    }
}

if ($Minutes -le 0) {
    $answer = Read-Host $(if ($ja) { '何分ごとに確かめますか（5 以上の整数。Enter だけなら 30）' } else { 'Check every how many minutes? (a whole number, 5 or more; just Enter for 30)' })
    $answer = ('' + $answer).Trim()
    if ($answer -eq '') { $Minutes = 30 }
    elseif (-not [int]::TryParse($answer, [ref]$Minutes)) { $Minutes = -1 }
}
# Task Scheduler repeats a task at most every 31 days (44640 minutes).
if ($Minutes -lt 5 -or $Minutes -gt 44640) {
    Say '間隔は 5〜44640 分（31 日）の整数にしてください。何も変えていません。' 'The interval must be a whole number from 5 to 44640 minutes (31 days). Nothing was changed.'
    exit 1
}

if (-not $AcceptRisk) {
    $answer = Read-Host $(if ($ja) { ('上の内容に同意して、' + $Minutes + ' 分ごとに確かめるよう入れますか？ (y/N)') } else { ('Agree to the above and check every ' + $Minutes + ' minutes? (y/N)') })
    if (('' + $answer).Trim() -notmatch '^(y|yes|はい)$') {
        Say '入れませんでした。' 'Not installed.'
        exit 1
    }
}

# Copy poll.ps1 to a fixed place (the downloaded folder can be deleted afterwards).
New-Item -ItemType Directory -Force -Path $target | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'poll.ps1') -Destination $poll -Force
Unblock-File -LiteralPath $poll -ErrorAction SilentlyContinue

# conhost.exe --headless runs PowerShell with no console window at all (also when Windows Terminal is the default terminal).
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$ps = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$conhost = Join-Path $env:SystemRoot 'System32\conhost.exe'
$arguments = '--headless "' + $ps + '" -NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + $poll + '" -Minutes ' + $Minutes
$action = New-ScheduledTaskAction -Execute $conhost -Argument $arguments -WorkingDirectory $target
$every = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes($Minutes) -RepetitionInterval (New-TimeSpan -Minutes $Minutes)
$logon = New-ScheduledTaskTrigger -AtLogOn -User $user
$logon.Delay = 'PT1M'
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 3) `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$description = 'DisplayDeck Antigravity usage add-on: runs agy -p /usage every ' + $Minutes + ' minutes and writes the limits for DisplayDeck. https://github.com/willailora/DisplayDeck/tree/main/displaydeck-usage/Antigravity'
Register-ScheduledTask -TaskName $taskName -Description $description -Action $action -Trigger @($every, $logon) `
    -Settings $settings -Principal $principal -Force | Out-Null

# Run once now and show the result.
$before = if (Test-Path -LiteralPath $runLog) { (Get-Item -LiteralPath $runLog).LastWriteTimeUtc } else { [DateTime]::MinValue }
Start-ScheduledTask -TaskName $taskName
Say '登録しました。1 回目を動かしています…' 'Installed. Running it once now…'
$deadline = (Get-Date).AddSeconds(90)
do {
    Start-Sleep -Seconds 2
    $done = (Test-Path -LiteralPath $runLog) -and (Get-Item -LiteralPath $runLog).LastWriteTimeUtc -gt $before
} until ($done -or (Get-Date) -gt $deadline)

Write-Host ''
if ($done) {
    $line = (Get-Content -LiteralPath $runLog -Raw -Encoding UTF8).Trim()
    if ($line -match '  ok: ') { Say ('うまくいきました: ' + $line) ('It worked: ' + $line) }
    elseif ($line -match 'too old') {
        Say ('この agy は古いので（1.1.11 より前）、タスクを止めました。agy update で更新してから、install.cmd をもう一度動かしてください。') `
            ('This agy is too old (before 1.1.11), so the task was turned off. Update it with agy update, then run install.cmd again.')
        exit 1
    }
    elseif ($line -match 'DisplayDeck is not running') { Say ('DisplayDeck が動いていないので、今回は何もしませんでした（DisplayDeck を起動すると次から届きます）: ' + $line) ('DisplayDeck is not running, so nothing was done this time (it will start once DisplayDeck runs): ' + $line) }
    else { Say ('うまくいきませんでした: ' + $line) ('It did not work: ' + $line) }
} else {
    Say ('1 回目の結果をまだ確かめられません。あとで ' + $runLog + ' を見てください。') ('The first run has not finished yet. Check ' + $runLog + ' later.')
}
Write-Host ''
Say ($Minutes.ToString() + ' 分ごとに確かめます（タスク「' + $taskName + '」）。間隔を変えるときは install.cmd をもう一度、外すときは uninstall.cmd。') `
    ('It checks every ' + $Minutes + ' minutes (task "' + $taskName + '"). Run install.cmd again to change the interval, or uninstall.cmd to remove it.')
exit 0
