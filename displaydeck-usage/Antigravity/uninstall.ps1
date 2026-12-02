# DisplayDeck - Antigravity usage component: uninstall (MIT License, ailora will)
# Removes the scheduled task, the copied poll.ps1 and the file it wrote.
# 部品を外す: タスク・写した poll.ps1・書いたファイルを消す。
$ErrorActionPreference = 'Stop'
$ja = (Get-UICulture).Name -like 'ja*'
function Say([string]$jaText, [string]$enText) { if ($ja) { Write-Host $jaText } else { Write-Host $enText } }

$taskName = 'DisplayDeck Antigravity usage'
$dir = Join-Path $env:USERPROFILE '.displaydeck'
$target = Join-Path $dir 'antigravity'
$out = Join-Path $dir 'antigravity-cli-usage.json'

$task = Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
if ($task) {
    Stop-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    Say ('タスク「' + $taskName + '」を消しました。') ('Removed the task "' + $taskName + '".')
} else {
    Say ('タスク「' + $taskName + '」はありませんでした。') ('The task "' + $taskName + '" was not there.')
}
if (Test-Path -LiteralPath $target) { Remove-Item -LiteralPath $target -Recurse -Force; Say ('消しました: ' + $target) ('Removed: ' + $target) }
foreach ($f in @($out, ($out + '.tmp'))) {
    if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f -Force; Say ('消しました: ' + $f) ('Removed: ' + $f) }
}
Say 'DisplayDeck のカードには、最後に届いた値がそのまま残ります。' 'The DisplayDeck card keeps the last values it received.'
exit 0
