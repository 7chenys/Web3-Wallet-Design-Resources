@echo off
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js is required. You can also open index.html directly.
  pause
  exit /b 1
)
echo Open http://127.0.0.1:8778/ in your browser.
node serve.mjs
pause
