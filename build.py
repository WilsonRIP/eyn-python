#!/usr/bin/env python3
"""
Build script for EYN Python CLI application

This script automates the process of compiling the EYN Python CLI
into a standalone executable using PyInstaller.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
import platform

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔨 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Command: {command}")
        print(f"   Error: {e.stderr}")
        return False

def clean_build_directories():
    """Clean previous build artifacts."""
    print("🧹 Cleaning previous build artifacts...")
    
    dirs_to_clean = ['build', 'dist', '__pycache__']
    for dir_name in dirs_to_clean:
        if Path(dir_name).exists():
            shutil.rmtree(dir_name)
            print(f"   Removed {dir_name}/")
    
    # Clean .pyc files
    for pyc_file in Path('.').rglob('*.pyc'):
        pyc_file.unlink()
    
    print("✅ Cleanup completed")
    return True

def install_build_dependencies():
    """Install PyInstaller and build dependencies."""
    print("📦 Installing build dependencies...")
    
    commands = [
        "pip install --upgrade pip",
        "pip install pyinstaller>=6.0.0",
        "pip install -e .[build]"
    ]
    
    for cmd in commands:
        if not run_command(cmd, f"Running: {cmd}"):
            return False
    
    return True

def build_executable():
    """Build the executable using PyInstaller."""
    print("🏗️ Building executable...")
    
    # Use the spec file for custom configuration
    spec_file = "eyn_python.spec"
    if not Path(spec_file).exists():
        print(f"❌ Spec file {spec_file} not found")
        return False
    
    cmd = f"python -m PyInstaller {spec_file} --clean --noconfirm"
    return run_command(cmd, "Building executable with PyInstaller")

def create_distribution():
    """Create a distribution package."""
    print("📦 Creating distribution package...")
    
    dist_dir = Path("dist")
    if not dist_dir.exists():
        print("❌ Dist directory not found. Build may have failed.")
        return False
    
    # Find the executable
    exe_files = list(dist_dir.glob("eyn*"))
    if not exe_files:
        print("❌ No executable found in dist directory")
        return False
    
    exe_file = exe_files[0]
    print(f"✅ Executable created: {exe_file}")
    
    # Create a release directory
    release_dir = Path("release")
    if release_dir.exists():
        shutil.rmtree(release_dir)
    release_dir.mkdir()
    
    # Copy executable to release directory
    shutil.copy2(exe_file, release_dir / exe_file.name)
    
    # Create a README for the release
    readme_content = f"""# EYN Python CLI - Standalone Executable

## Version: 0.1.0
## Platform: {platform.system()} {platform.machine()}
## Build Date: {Path(__file__).stat().st_mtime}

## Usage

Run the executable directly:

```bash
./{exe_file.name} --help
```

## Available Commands

- **Download**: YouTube, Instagram, TikTok videos
- **Convert**: Media format conversion
- **AI Features**: Background removal, AI models
- **Media Processing**: Image processing, OCR, PDF tools
- **System Tools**: System information, network tools
- **Web Scraping**: HTML extraction, screenshots
- **And much more!**

## Examples

```bash
# Download a YouTube video
./{exe_file.name} download https://youtube.com/watch?v=VIDEO_ID

# Remove background from an image using AI
./{exe_file.name} ai-bg-remove https://example.com/image.jpg

# Convert video format
./{exe_file.name} convert input.mp4 --to webm

# Get system information
./{exe_file.name} specs
```

## AI Features

The application includes AI-powered features:
- Background removal using Eden AI
- Multiple AI providers (PicsArt, Remove.bg, Clipdrop)
- AI model management and testing

## Support

For issues and feature requests, please visit the project repository.

---
Built with ❤️ by Luke (WilsonIIRIP)
"""
    
    (release_dir / "README.md").write_text(readme_content)
    
    print(f"✅ Distribution package created in {release_dir}/")
    print(f"   Executable: {exe_file.name}")
    print(f"   README: README.md")
    
    return True

def test_executable():
    """Test the compiled executable."""
    print("🧪 Testing executable...")
    
    release_dir = Path("release")
    if not release_dir.exists():
        print("❌ Release directory not found")
        return False
    
    exe_files = list(release_dir.glob("eyn*"))
    if not exe_files:
        print("❌ No executable found in release directory")
        return False
    
    exe_file = exe_files[0]
    
    # Test basic functionality
    test_commands = [
        f'"{exe_file}" --help',
        f'"{exe_file}" ai-models',
        f'"{exe_file}" specs'
    ]
    
    for cmd in test_commands:
        if not run_command(cmd, f"Testing: {cmd}"):
            print(f"⚠️ Warning: Test command failed: {cmd}")
    
    print("✅ Executable testing completed")
    return True

def main():
    """Main build process."""
    print("🚀 EYN Python CLI - Build Script")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not Path("pyproject.toml").exists():
        print("❌ pyproject.toml not found. Please run this script from the project root.")
        return 1
    
    # Build steps
    steps = [
        ("Clean build directories", clean_build_directories),
        ("Install build dependencies", install_build_dependencies),
        ("Build executable", build_executable),
        ("Create distribution", create_distribution),
        ("Test executable", test_executable),
    ]
    
    for step_name, step_func in steps:
        print(f"\n📋 Step: {step_name}")
        if not step_func():
            print(f"❌ Build failed at step: {step_name}")
            return 1
    
    print("\n🎉 Build completed successfully!")
    print("\n📦 Distribution package created in 'release/' directory")
    print("   You can now distribute the executable to users.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
