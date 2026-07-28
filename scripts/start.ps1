# 一键启动本机 API + Web UI（Windows PowerShell）
# 用法：在仓库根目录执行  .\scripts\start.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$env:PYTHONPATH = Join-Path $Root "src"
if (-not $env:ES_DATA_DIR) {
    $env:ES_DATA_DIR = Join-Path $env:USERPROFILE ".es_app"
}
if (-not $env:ES_BIND) {
    $env:ES_BIND = "127.0.0.1"
}
if (-not $env:OLLAMA_HOST) {
    $env:OLLAMA_HOST = "http://127.0.0.1:11434"
}
if (-not $env:WHISPER_MODEL) {
    $env:WHISPER_MODEL = "large-v3"
}
if (-not $env:SPEECH_TIMEOUT_SEC) {
    $env:SPEECH_TIMEOUT_SEC = "30"
}
# 禁止默认开启 Fake。仅 CI/e2e 显式设置 ES_SPEECH_FAKE=1。
# 人验收必须 Fake 关闭：Remove-Item Env:ES_SPEECH_FAKE -ErrorAction SilentlyContinue

Write-Host "ES_DATA_DIR=$($env:ES_DATA_DIR)"
Write-Host "WHISPER_MODEL=$($env:WHISPER_MODEL)  SPEECH_TIMEOUT_SEC=$($env:SPEECH_TIMEOUT_SEC)"
Write-Host "ES_SPEECH_FAKE=$($env:ES_SPEECH_FAKE)  (空/0=本机 Whisper；勿用于人验收 Fake)"
Write-Host "Open: http://127.0.0.1:8000/ui/  → 第 5 节「发音评测」"
Write-Host "API docs: http://127.0.0.1:8000/docs"
Write-Host ""

python -m uvicorn es_app.main:create_app --factory --host $env:ES_BIND --port 8000 --reload
