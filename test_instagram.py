#!/usr/bin/env python3
"""
Test script for Instagram video downloader functionality.
This script tests the enhanced Instagram downloader with VP9 conversion.
"""

import asyncio
from pathlib import Path
from eyn_python.download.instagram import download_instagram_video
from eyn_python.logging import console

async def test_instagram_download():
    """Test the Instagram downloader with a sample URL."""
    
    # Test URL (you can replace this with any public Instagram video URL)
    test_url = "https://www.instagram.com/p/C1QZQZQZQZQ/"  # This is a placeholder URL
    
    # Output path
    output_path = Path("test_instagram_video.mp4")
    
    console().print("[blue]Testing Instagram video downloader...[/blue]")
    console().print(f"[blue]Test URL: {test_url}[/blue]")
    console().print(f"[blue]Output path: {output_path}[/blue]")
    
    try:
        # Test with VP9 conversion enabled
        console().print("[blue]Testing with VP9 conversion enabled...[/blue]")
        await download_instagram_video(test_url, output_path, auto_convert_vp9=True)
        
        if output_path.exists():
            console().print(f"[green]✓ Test successful! Video saved to {output_path}[/green]")
            console().print(f"[blue]File size: {output_path.stat().st_size} bytes[/blue]")
        else:
            console().print("[red]✗ Test failed - output file not found[/red]")
            
    except Exception as e:
        console().print(f"[red]✗ Test failed with error: {e}[/red]")
        console().print("[yellow]Note: This might be expected if the test URL is not accessible[/yellow]")

def test_imports():
    """Test that all required modules can be imported."""
    console().print("[blue]Testing imports...[/blue]")
    
    try:
        from eyn_python.download.instagram import InstagramDownloader, download_instagram_video
        from eyn_python.convert import convert_single
        from eyn_python.config import ConvertSettings, ConvertVideoSettings
        from eyn_python.media.ffprobe import ffprobe_json
        console().print("[green]✓ All imports successful[/green]")
        return True
    except ImportError as e:
        console().print(f"[red]✗ Import error: {e}[/red]")
        return False

def main():
    """Main test function."""
    console().print("[bold blue]Instagram Downloader Test Suite[/bold blue]")
    console().print("=" * 50)
    
    # Test imports first
    if not test_imports():
        console().print("[red]Import test failed. Please check your installation.[/red]")
        return
    
    console().print()
    
    # Test the actual download (this will likely fail with the placeholder URL, but that's expected)
    console().print("[yellow]Note: The download test uses a placeholder URL and will likely fail.[/yellow]")
    console().print("[yellow]To test with a real URL, replace the test_url in the script.[/yellow]")
    console().print()
    
    asyncio.run(test_instagram_download())
    
    console().print()
    console().print("[bold green]Test completed![/bold green]")
    console().print("[blue]To test with a real Instagram video URL:[/blue]")
    console().print("[blue]1. Replace the test_url in this script with a real Instagram post URL[/blue]")
    console().print("[blue]2. Run: python test_instagram.py[/blue]")
    console().print("[blue]3. Or use the CLI: eyn dl ig <instagram_url>[/blue]")

if __name__ == "__main__":
    main()
