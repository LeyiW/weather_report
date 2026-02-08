# 启动Chrome调试模式并运行脚本
Write-Host "正在启动Chrome调试模式..." -ForegroundColor Green

# 查找Chrome路径
$chromePath = $null
if (Test-Path "C:\Program Files\Google\Chrome\Application\chrome.exe") {
    $chromePath = "C:\Program Files\Google\Chrome\Application\chrome.exe"
} elseif (Test-Path "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") {
    $chromePath = "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
}

if (-not $chromePath) {
    Write-Host "错误: 未找到Chrome浏览器" -ForegroundColor Red
    exit 1
}

# 创建临时目录
$tempDir = "$env:TEMP\chrome_debug_scraper"
if (-not (Test-Path $tempDir)) {
    New-Item -ItemType Directory -Path $tempDir | Out-Null
}

# 启动Chrome调试模式
Write-Host "正在启动Chrome（调试端口9222）..." -ForegroundColor Yellow
Start-Process -FilePath $chromePath -ArgumentList "--remote-debugging-port=9222", "--user-data-dir=`"$tempDir`"", "--new-window"

# 等待Chrome启动
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "Chrome已启动，请在浏览器中登录小红书" -ForegroundColor Yellow
Write-Host "登录完成后，按任意键继续..." -ForegroundColor Yellow
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host ""

# 等待用户确认
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

# 运行Python脚本
Write-Host ""
Write-Host "正在运行抓取脚本..." -ForegroundColor Green
$scriptPath = Join-Path $PSScriptRoot "fans_scraper.py"
python $scriptPath -u "雷军"

Write-Host ""
Write-Host "按任意键退出..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
