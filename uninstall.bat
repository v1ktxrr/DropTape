@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0uninstall.ps1" %*
set "EXIT_CODE=%ERRORLEVEL%"
if /i not "%DROPTAPE_NO_PAUSE%"=="1" (
  echo %cmdcmdline% | find /i "/c" >nul && pause
)
exit /b %EXIT_CODE%
