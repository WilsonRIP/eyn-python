# 🚀 EYN Python CLI - Installation Guide

## 📋 Installation Options

You have several options to make the EYN Python CLI executable available system-wide:

### Option 1: User Installation (Recommended)
**Best for**: Most users, no admin rights required

```bash
# Run from the project directory
.\install-user.bat
```

**What it does**:
- Installs to `%USERPROFILE%\AppData\Local\EYN-Python\`
- Adds to user PATH
- Works for current user only
- No admin rights required

### Option 2: System Installation
**Best for**: System-wide access, requires admin rights

```bash
# Run as administrator
.\install.bat
```

**What it does**:
- Installs to `C:\Program Files\EYN-Python\`
- Adds to system PATH
- Works for all users
- Requires administrator privileges

### Option 3: Quick System Copy
**Best for**: Immediate system-wide access

```bash
# Run as administrator
.\copy-to-system.bat
```

**What it does**:
- Copies to `C:\Windows\System32\`
- Available immediately
- Works for all users
- Requires administrator privileges

## 🎯 Quick Start

### Step 1: Build the Application
```bash
# From the project directory
.\build.bat
```

### Step 2: Install System-Wide
```bash
# Choose one of these options:

# Option A: User installation (recommended)
.\install-user.bat

# Option B: System installation (requires admin)
.\install.bat

# Option C: Quick system copy (requires admin)
.\copy-to-system.bat
```

### Step 3: Test Installation
```bash
# Open a new command prompt and test
eyn --help
eyn ai-test
eyn ai-models
```

## 🔧 Manual Installation

If the automated scripts don't work, you can install manually:

### Method 1: Add to PATH
1. Copy `release\eyn.exe` to a permanent location (e.g., `C:\Tools\`)
2. Add that directory to your system PATH:
   - Open System Properties → Advanced → Environment Variables
   - Edit PATH variable
   - Add the directory containing `eyn.exe`

### Method 2: Create a Batch File
1. Create a batch file called `eyn.bat` in a directory that's in your PATH
2. Add this content:
```batch
@echo off
"C:\path\to\your\eyn.exe" %*
```

## 🧪 Testing Installation

After installation, test from any directory:

```bash
# Test basic functionality
eyn --help

# Test AI features
eyn ai-test
eyn ai-models

# Test other features
eyn specs
eyn pubip
```

## 🚀 Usage Examples

Once installed, you can use EYN from anywhere:

```bash
# AI Background Removal
eyn ai-bg-remove https://example.com/image.jpg
eyn ai-bg-remove https://example.com/image.jpg --provider picsart --output result.png

# Media Download
eyn dl https://youtube.com/watch?v=VIDEO_ID

# System Information
eyn specs
eyn netinfo
eyn top

# Image Processing
eyn img resize photo.jpg --width 800
eyn ocr document.png

# And much more!
```

## 🔄 Updating

To update the installation:

1. **Rebuild**: Run `.\build.bat` to create a new executable
2. **Reinstall**: Run the same installation script you used before
3. **Test**: Verify the update with `eyn --help`

## 🐛 Troubleshooting

### "eyn is not recognized"
- **Cause**: Not in PATH or PATH not updated
- **Solution**: Restart command prompt or run installation script again

### "Access denied" during installation
- **Cause**: Need administrator privileges
- **Solution**: Right-click installation script and "Run as administrator"

### Installation script fails
- **Cause**: Missing release folder or executable
- **Solution**: Run `.\build.bat` first to create the executable

### PATH not updating
- **Cause**: System needs to refresh environment variables
- **Solution**: Restart command prompt or reboot computer

## 📁 File Locations

After installation, files are located at:

### User Installation
- **Executable**: `%USERPROFILE%\AppData\Local\EYN-Python\eyn.exe`
- **Documentation**: `%USERPROFILE%\AppData\Local\EYN-Python\README.md`

### System Installation
- **Executable**: `C:\Program Files\EYN-Python\eyn.exe`
- **Documentation**: `C:\Program Files\EYN-Python\README.md`

### Quick System Copy
- **Executable**: `C:\Windows\System32\eyn.exe`

## 🎉 Success!

Once installed, you can run EYN Python CLI from anywhere on your system with all AI features ready to use!

---

**Need help?** Check the README.md in the release folder or run `eyn --help` for command documentation.
