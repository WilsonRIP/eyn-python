@echo off
echo 🚀 EYN Python CLI - Windows Build Script
echo ================================================

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.11+ and try again
    pause
    exit /b 1
)

echo ✅ Python found

REM Clean previous builds
echo 🧹 Cleaning previous build artifacts...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist release rmdir /s /q release
echo ✅ Cleanup completed

REM Install build dependencies
echo 📦 Installing build dependencies...
pip install --upgrade pip
if errorlevel 1 (
    echo ❌ Failed to upgrade pip
    pause
    exit /b 1
)

pip install pyinstaller>=6.0.0
if errorlevel 1 (
    echo ❌ Failed to install PyInstaller
    pause
    exit /b 1
)

pip install -e .[build]
if errorlevel 1 (
    echo ❌ Failed to install project dependencies
    pause
    exit /b 1
)

echo ✅ Dependencies installed

REM Build the executable
echo 🏗️ Building executable...
python -m PyInstaller eyn_python.spec --clean --noconfirm
if errorlevel 1 (
    echo ❌ Build failed
    pause
    exit /b 1
)

echo ✅ Build completed

REM Create release directory
echo 📦 Creating distribution package...
mkdir release

REM Copy executable to release directory
for %%f in (dist\eyn.exe) do (
    if exist "%%f" (
        copy "%%f" "release\"
        echo ✅ Executable copied to release directory
    ) else (
        echo ❌ Executable not found in dist directory
        pause
        exit /b 1
    )
)

REM Create README for release
echo # EYN Python CLI - Standalone Executable > release\README.md
echo. >> release\README.md
echo ## Usage >> release\README.md
echo. >> release\README.md
echo Run the executable directly: >> release\README.md
echo. >> release\README.md
echo ```bash >> release\README.md
echo eyn.exe --help >> release\README.md
echo ``` >> release\README.md
echo. >> release\README.md
echo ## AI Features >> release\README.md
echo. >> release\README.md
echo - Background removal using AI >> release\README.md
echo - Multiple AI providers (PicsArt, Remove.bg, Clipdrop) >> release\README.md
echo - AI model management and testing >> release\README.md
echo. >> release\README.md
echo ## Examples >> release\README.md
echo. >> release\README.md
echo ```bash >> release\README.md
echo # Download a YouTube video >> release\README.md
echo eyn.exe download https://youtube.com/watch?v=VIDEO_ID >> release\README.md
echo. >> release\README.md
echo # Remove background from an image using AI >> release\README.md
echo eyn.exe ai-bg-remove https://example.com/image.jpg >> release\README.md
echo. >> release\README.md
echo # Get system information >> release\README.md
echo eyn.exe specs >> release\README.md
echo ``` >> release\README.md

echo ✅ README created

REM Test the executable
echo 🧪 Testing executable...
release\eyn.exe --help >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Warning: Executable test failed
) else (
    echo ✅ Executable test passed
)

echo.
echo 🎉 Build completed successfully!
echo.
echo 📦 Distribution package created in 'release\' directory
echo    You can now distribute the executable to users.
echo.
echo 📋 Files created:
echo    - release\eyn.exe (Main executable)
echo    - release\README.md (Usage instructions)
echo.
pause
