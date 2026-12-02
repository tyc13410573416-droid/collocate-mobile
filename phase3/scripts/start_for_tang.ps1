# 一键启动“给汤永超前端的后端”：MCP 3001 + Flask 5050（含跨域白名单）。
$ErrorActionPreference = "Stop"
$py = "C:\Python314\python.exe"
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

function Stop-Port($port) {
    $owner = Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue |
             Select-Object -ExpandProperty OwningProcess -First 1
    if ($owner) { Stop-Process -Id $owner -Force; Start-Sleep -Seconds 1 }
}

Stop-Port 3001
Stop-Port 5050

New-Item -ItemType Directory -Force -Path (Join-Path $root ".work") | Out-Null

Start-Process -FilePath $py -ArgumentList "server.py","--http","3001" `
  -WorkingDirectory (Join-Path $root "phase1\mcp_server") -WindowStyle Hidden `
  -RedirectStandardOutput (Join-Path $root ".work\mcp-3001.log") `
  -RedirectStandardError (Join-Path $root ".work\mcp-3001.err.log") | Out-Null
Start-Sleep -Seconds 3

$secret = [string](docker exec nexent-runtime printenv JWT_SECRET).Trim()
$uid = "a76a770b-96c3-4085-a17a-ca569959a652"
function B64Url([byte[]]$b) { [Convert]::ToBase64String($b).TrimEnd("=").Replace("+","-").Replace("/","_") }
$now = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$h = B64Url ([Text.Encoding]::UTF8.GetBytes('{"alg":"HS256","typ":"JWT"}'))
$p = B64Url ([Text.Encoding]::UTF8.GetBytes(('{"sub":"'+$uid+'","role":"authenticated","aud":"authenticated","email":"lxuan222@163.com","iat":'+$now+',"exp":'+($now+86400)+'}')))
$hmac = [Security.Cryptography.HMACSHA256]::new([Text.Encoding]::UTF8.GetBytes($secret))
$token = $h+"."+$p+"."+(B64Url ($hmac.ComputeHash([Text.Encoding]::UTF8.GetBytes($h+"."+$p))))
[IO.File]::WriteAllText((Join-Path $root ".work\nexent-token.txt"), $token, [Text.Encoding]::UTF8)

$env:NEXENT_IMAGE_MODE = "two-stage"
$env:NEXENT_BASE_URL = "http://127.0.0.1:5014/api"
$env:NEXENT_IMAGE_AGENT_ID = "3"
$env:NEXENT_API_KEY = $token
$env:NEXENT_ATTACHMENT_BUCKET = "nexent"
$env:IMAGE_ALLOWED_ORIGINS = "https://tyc13410573416-droid.github.io,https://*.github.io,http://127.0.0.1:5050,http://localhost:5050"
$env:APP_MODE = "demo"
$env:PORT = "5050"

Start-Process -FilePath $py -ArgumentList "app.py" `
  -WorkingDirectory (Join-Path $root "phase1") -WindowStyle Hidden `
  -RedirectStandardOutput (Join-Path $root ".work\flask-5050.log") `
  -RedirectStandardError (Join-Path $root ".work\flask-5050.err.log") | Out-Null
Start-Sleep -Seconds 6

Write-Output "MCP : http://127.0.0.1:3001/mcp"
Write-Output "Flask: http://127.0.0.1:5050"
Write-Output "给汤的下一步：把 5050 暴露成 HTTPS（cloudflared/ngrok），把地址填进他页面『关于本演示』。"
