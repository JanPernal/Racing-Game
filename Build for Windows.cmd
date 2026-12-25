@echo off
rem Double-click: builds the game on this PC and offers to download what is missing. The work is done by tools\windows\build.ps1, options are explained there.
setlocal
pushd "%~dp0"
if not exist "tools\windows\build.ps1" (
  echo The rest of the project is missing. If this is a zip file, right-click it and choose "Extract All" first.
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "tools\windows\build.ps1" %*
set RESULT=%ERRORLEVEL%
popd
if /i not "%~1"=="-Yes" pause
exit /b %RESULT%
