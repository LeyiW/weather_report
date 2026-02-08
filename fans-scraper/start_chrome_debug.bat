@echo off
echo 正在启动Chrome调试模式...
echo 请在新打开的Chrome窗口中登录小红书，然后运行Python脚本
echo.

REM 查找Chrome安装路径
set CHROME_PATH=
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe
) else (
    echo 未找到Chrome，请手动指定路径
    pause
    exit
)

REM 创建临时目录
if not exist "C:\temp\chrome_debug" mkdir "C:\temp\chrome_debug"

REM 启动Chrome
start "" "%CHROME_PATH%" --remote-debugging-port=9222 --remote-allow-origins=* --user-data-dir="C:\temp\chrome_debug"

echo.
echo Chrome已启动，请在浏览器中登录小红书，然后运行: python fans_scraper.py
pause
