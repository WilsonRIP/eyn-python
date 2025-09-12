@echo off
echo 🚀 EYN Python CLI - Quick System Copy
echo ======================================

REM Get the current directory
set "SOURCE_DIR=%~dp0release"
set "SYSTEM_DIR=C:\Windows\System32"

echo 📁 Source: %SOURCE_DIR%
echo 📁 Target: %SYSTEM_DIR%

REM Check if eyn.exe exists
if not exist "%SOURCE_DIR%\eyn.exe" (
    echo ❌ Error: eyn.exe not found in release folder
    echo Please run the build script first: .\build.bat
    pause
    exit /b 1
)

echo.
echo 🔧 Copying to system directory...

REM Copy executable to system directory (requires admin rights)
copy "%SOURCE_DIR%\eyn.exe" "%SYSTEM_DIR%\"
if errorlevel 1 (
    echo ❌ Failed to copy to system directory
    echo This requires administrator privileges
    echo.
    echo Alternative: Run this script as administrator
    echo Right-click on this file and select "Run as administrator"
    pause
    exit /b 1
)

echo ✅ Successfully copied to system directory
echo.
echo 🎉 Installation completed!
echo.
echo 🚀 Usage:
echo    You can now run 'eyn' from anywhere in the command prompt
echo.
echo 💡 Test it:
echo    eyn --help
echo    eyn ai-test
echo.
pause
