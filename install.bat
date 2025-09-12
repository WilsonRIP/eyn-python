@echo off
echo 🚀 EYN Python CLI - System Installation
echo ========================================

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ Running with administrator privileges
) else (
    echo ⚠️ Warning: Not running as administrator
    echo Some installation steps may require admin rights
    echo.
)

REM Get the current directory (where the release folder is)
set "INSTALL_DIR=%~dp0release"
set "TARGET_DIR=C:\Program Files\EYN-Python"

echo 📁 Installation directory: %TARGET_DIR%
echo 📁 Source directory: %INSTALL_DIR%

REM Check if eyn.exe exists in release folder
if not exist "%INSTALL_DIR%\eyn.exe" (
    echo ❌ Error: eyn.exe not found in release folder
    echo Please run the build script first: .\build.bat
    pause
    exit /b 1
)

echo.
echo 🔧 Installing EYN Python CLI...

REM Create target directory
if not exist "%TARGET_DIR%" (
    mkdir "%TARGET_DIR%"
    echo ✅ Created installation directory
) else (
    echo ✅ Installation directory already exists
)

REM Copy executable
copy "%INSTALL_DIR%\eyn.exe" "%TARGET_DIR%\"
if errorlevel 1 (
    echo ❌ Failed to copy executable
    pause
    exit /b 1
)
echo ✅ Copied executable to %TARGET_DIR%

REM Copy documentation
if exist "%INSTALL_DIR%\README.md" (
    copy "%INSTALL_DIR%\README.md" "%TARGET_DIR%\"
    echo ✅ Copied documentation
)

REM Add to PATH (requires admin rights)
echo.
echo 🔧 Adding to system PATH...

REM Get current PATH
for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v PATH 2^>nul') do set "CURRENT_PATH=%%B"

REM Check if already in PATH
echo %CURRENT_PATH% | find /i "%TARGET_DIR%" >nul
if %errorLevel% == 0 (
    echo ✅ Already in system PATH
) else (
    REM Add to PATH
    setx PATH "%CURRENT_PATH%;%TARGET_DIR%" /M >nul 2>&1
    if errorlevel 1 (
        echo ⚠️ Warning: Could not add to system PATH (requires admin rights)
        echo You can manually add this directory to your PATH:
        echo %TARGET_DIR%
        echo.
        echo Or run this script as administrator
    ) else (
        echo ✅ Added to system PATH
    )
)

echo.
echo 🎉 Installation completed!
echo.
echo 📋 What was installed:
echo    - Executable: %TARGET_DIR%\eyn.exe
echo    - Documentation: %TARGET_DIR%\README.md
echo.
echo 🚀 Usage:
echo    You can now run 'eyn' from anywhere in the command prompt
echo.
echo 💡 Examples:
echo    eyn --help
echo    eyn ai-test
echo    eyn ai-models
echo    eyn specs
echo.
echo ⚠️ Note: You may need to restart your command prompt for PATH changes to take effect
echo.
pause
