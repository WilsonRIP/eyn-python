@echo off
echo 🚀 EYN Python CLI - User Installation
echo ======================================

REM Get the current directory (where the release folder is)
set "INSTALL_DIR=%~dp0release"
set "USER_DIR=%USERPROFILE%\AppData\Local\EYN-Python"

echo 📁 Installation directory: %USER_DIR%
echo 📁 Source directory: %INSTALL_DIR%

REM Check if eyn.exe exists in release folder
if not exist "%INSTALL_DIR%\eyn.exe" (
    echo ❌ Error: eyn.exe not found in release folder
    echo Please run the build script first: .\build.bat
    pause
    exit /b 1
)

echo.
echo 🔧 Installing EYN Python CLI for current user...

REM Create user directory
if not exist "%USER_DIR%" (
    mkdir "%USER_DIR%"
    echo ✅ Created user installation directory
) else (
    echo ✅ User installation directory already exists
)

REM Copy executable
copy "%INSTALL_DIR%\eyn.exe" "%USER_DIR%\"
if errorlevel 1 (
    echo ❌ Failed to copy executable
    pause
    exit /b 1
)
echo ✅ Copied executable to %USER_DIR%

REM Copy documentation
if exist "%INSTALL_DIR%\README.md" (
    copy "%INSTALL_DIR%\README.md" "%USER_DIR%\"
    echo ✅ Copied documentation
)

REM Add to user PATH
echo.
echo 🔧 Adding to user PATH...

REM Get current user PATH
for /f "tokens=2*" %%A in ('reg query "HKCU\Environment" /v PATH 2^>nul') do set "CURRENT_PATH=%%B"

REM Check if already in PATH
echo %CURRENT_PATH% | find /i "%USER_DIR%" >nul
if %errorLevel% == 0 (
    echo ✅ Already in user PATH
) else (
    REM Add to user PATH
    if defined CURRENT_PATH (
        setx PATH "%CURRENT_PATH%;%USER_DIR%"
    ) else (
        setx PATH "%USER_DIR%"
    )
    if errorlevel 1 (
        echo ❌ Failed to add to user PATH
        pause
        exit /b 1
    )
    echo ✅ Added to user PATH
)

echo.
echo 🎉 Installation completed!
echo.
echo 📋 What was installed:
echo    - Executable: %USER_DIR%\eyn.exe
echo    - Documentation: %USER_DIR%\README.md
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
echo 🔄 To test immediately, run:
echo    "%USER_DIR%\eyn.exe" --help
echo.
pause
