@echo off
echo 🧪 EYN Python CLI - Installation Test
echo =====================================

echo Testing installation from different locations...
echo.

REM Test from current directory
echo 📍 Testing from current directory:
if exist "release\eyn.exe" (
    echo ✅ Found release\eyn.exe
    release\eyn.exe --help >nul 2>&1
    if errorlevel 1 (
        echo ❌ release\eyn.exe failed to run
    ) else (
        echo ✅ release\eyn.exe works
    )
) else (
    echo ❌ release\eyn.exe not found
)

echo.

REM Test from user installation
echo 📍 Testing from user installation:
if exist "%USERPROFILE%\AppData\Local\EYN-Python\eyn.exe" (
    echo ✅ Found user installation
    "%USERPROFILE%\AppData\Local\EYN-Python\eyn.exe" --help >nul 2>&1
    if errorlevel 1 (
        echo ❌ User installation failed to run
    ) else (
        echo ✅ User installation works
    )
) else (
    echo ❌ User installation not found
)

echo.

REM Test from system installation
echo 📍 Testing from system installation:
if exist "C:\Program Files\EYN-Python\eyn.exe" (
    echo ✅ Found system installation
    "C:\Program Files\EYN-Python\eyn.exe" --help >nul 2>&1
    if errorlevel 1 (
        echo ❌ System installation failed to run
    ) else (
        echo ✅ System installation works
    )
) else (
    echo ❌ System installation not found
)

echo.

REM Test from system32
echo 📍 Testing from system32:
if exist "C:\Windows\System32\eyn.exe" (
    echo ✅ Found system32 installation
    "C:\Windows\System32\eyn.exe" --help >nul 2>&1
    if errorlevel 1 (
        echo ❌ System32 installation failed to run
    ) else (
        echo ✅ System32 installation works
    )
) else (
    echo ❌ System32 installation not found
)

echo.

REM Test PATH access
echo 📍 Testing PATH access:
eyn --help >nul 2>&1
if errorlevel 1 (
    echo ❌ 'eyn' command not found in PATH
    echo You may need to restart your command prompt
) else (
    echo ✅ 'eyn' command works from PATH
)

echo.
echo 🎯 Test completed!
echo.
echo 💡 To make 'eyn' available from anywhere:
echo    1. Run: .\install-user.bat (for current user)
echo    2. Or run: .\install.bat (for all users, requires admin)
echo    3. Or run: .\copy-to-system.bat (quick system-wide, requires admin)
echo.
pause
