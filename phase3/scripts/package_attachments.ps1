# 附件预打包：JSON / 截图 / Skill 模板 / 复现说明 打进一个 zip。
param([string]$OutZip = "")
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not $OutZip) { $OutZip = Join-Path (Split-Path -Parent $root) "MedTrace_附件包_20261130.zip" }
$stage = Join-Path $env:TEMP "medtrace_attachments_stage"
if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
New-Item -ItemType Directory -Force -Path $stage | Out-Null

Copy-Item (Join-Path $root "phase3\reports\submission_final.json") $stage -Force
Copy-Item (Join-Path $root "phase2\reports\tang_payloads") (Join-Path $stage "三态联调JSON") -Recurse -Force
Copy-Item (Join-Path $root "phase3\screenshots") (Join-Path $stage "截图40张") -Recurse -Force
Copy-Item (Join-Path $root "phase3\skill_templates") (Join-Path $stage "Skill模板") -Recurse -Force
Copy-Item (Join-Path $root "phase3\gitcode") (Join-Path $stage "GitCode骨架") -Recurse -Force
Copy-Item (Join-Path $root "phase3\reports\缺口清单_初稿.md") $stage -Force
Copy-Item (Join-Path $root "phase3\recording\录屏脚本_3分钟.md") $stage -Force

if (Test-Path -LiteralPath $OutZip) { Remove-Item -LiteralPath $OutZip -Force }
Compress-Archive -Path (Join-Path $stage "*") -DestinationPath $OutZip -CompressionLevel Optimal
Write-Output "wrote $OutZip"
