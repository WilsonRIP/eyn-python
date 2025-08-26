import asyncio
import json
import re
from pathlib import Path
from typing import Optional, Dict, Any
from urllib.parse import urlparse, parse_qs
import httpx
from playwright.async_api import async_playwright, Page

from eyn_python.download.progress import download_with_progress
from eyn_python.logging import console
from eyn_python.media.ffprobe import ffprobe_json


# Instagram headers to mimic a real browser
INSTAGRAM_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Cache-Control": "max-age=0",
}

class InstagramDownloader:
    """Enhanced Instagram video downloader with better error handling and modern techniques."""
    
    def __init__(self, auto_convert_vp9: bool = True):
        self.session = httpx.AsyncClient(
            headers=INSTAGRAM_HEADERS,
            follow_redirects=True,
            timeout=30.0
        )
        self._console = console()
        self.auto_convert_vp9 = auto_convert_vp9
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.aclose()
    
    def _extract_post_id(self, url: str) -> Optional[str]:
        """Extract Instagram post ID from URL."""
        patterns = [
            r'/p/([A-Za-z0-9_-]+)/',
            r'/reel/([A-Za-z0-9_-]+)/',
            r'/tv/([A-Za-z0-9_-]+)/',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def _extract_metadata(self, page_content: str) -> Dict[str, str]:
        """Extract video metadata (title, creator) from page content."""
        metadata = {}
        
        # Extract creator/username
        creator_patterns = [
            r'"username":"([^"]+)"',
            r'"owner":\s*{\s*"username":\s*"([^"]+)"',
            r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"',
            r'<title>([^<]+)</title>'
        ]
        
        for pattern in creator_patterns:
            match = re.search(pattern, page_content)
            if match:
                creator = match.group(1).strip()
                # Clean up creator name (remove Instagram suffix, etc.)
                if ' on Instagram' in creator:
                    creator = creator.replace(' on Instagram', '')
                metadata['creator'] = creator
                break
        
        # Extract video title/description
        title_patterns = [
            r'"caption":"([^"]+)"',
            r'"text":"([^"]+)"',
            r'<meta[^>]+property="og:description"[^>]+content="([^"]+)"',
            r'<meta[^>]+name="description"[^>]+content="([^"]+)"'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, page_content)
            if match:
                title = match.group(1).strip()
                # Clean up title (remove HTML entities, truncate if too long)
                title = re.sub(r'&[^;]+;', '', title)  # Remove HTML entities
                title = re.sub(r'[^\w\s\-_.]', '', title)  # Keep only safe characters
                title = title[:100]  # Truncate if too long
                if title:
                    metadata['title'] = title
                    break
        
        return metadata
    
    def _generate_filename(self, metadata: Dict[str, str], post_id: Optional[str] = None) -> str:
        """Generate a clean filename from metadata."""
        parts = []
        
        # Add creator if available
        if metadata.get('creator'):
            creator = metadata['creator'].replace(' ', '_')
            parts.append(creator)
        
        # Add title if available
        if metadata.get('title'):
            title = metadata['title'].replace(' ', '_')
            parts.append(title)
        
        # Add post ID as fallback
        if not parts and post_id:
            parts.append(post_id)
        
        # If still no parts, use generic name
        if not parts:
            parts.append('instagram_video')
        
        # Join parts and clean up
        filename = '_'.join(parts)
        filename = re.sub(r'[^\w\-_.]', '', filename)  # Remove unsafe characters
        filename = re.sub(r'_+', '_', filename)  # Replace multiple underscores with single
        
        return f"{filename}.mp4"
    
    def _normalize_url(self, url: str) -> str:
        """Normalize Instagram URL to standard format."""
        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"
        
        # Remove query parameters and fragments
        parsed = urlparse(url)
        clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        
        # Ensure it ends with /
        if not clean_url.endswith('/'):
            clean_url += '/'
            
        return clean_url
    
    def _detect_video_codec(self, video_path: Path) -> Optional[str]:
        """Detect the video codec using ffprobe."""
        try:
            probe_data = ffprobe_json(video_path)
            streams = probe_data.get('streams', [])
            
            for stream in streams:
                if stream.get('codec_type') == 'video':
                    return stream.get('codec_name')
            
            return None
        except Exception as e:
            self._console.print(f"[yellow]Warning: Could not detect video codec: {e}[/yellow]")
            return None
    
    def _convert_video_to_h264(self, input_path: Path, output_path: Path) -> bool:
        """Convert video to H.264 format for better compatibility."""
        try:
            self._console.print("[blue]Converting video to H.264 for better compatibility...[/blue]")
            
            # Use custom FFmpeg command to preserve audio properties and prevent speed issues
            import subprocess
            import tempfile
            
            # Create temporary output file
            temp_output = output_path.with_suffix('.temp.mp4')
            
            # Build FFmpeg command with specific audio preservation settings
            cmd = [
                'ffmpeg', '-y',  # Overwrite output file
                '-i', str(input_path),  # Input file
                '-c:v', 'libx264',  # Video codec
                '-preset', 'medium',  # Encoding preset
                '-crf', '23',  # Quality setting
                '-c:a', 'aac',  # Audio codec
                '-b:a', '192k',  # Audio bitrate
                '-ar', '48000',  # Force audio sample rate to 48kHz (standard)
                '-ac', '2',  # Force stereo audio
                '-avoid_negative_ts', 'make_zero',  # Handle timestamp issues
                '-fflags', '+genpts',  # Generate presentation timestamps
                '-movflags', '+faststart',  # Optimize for streaming
                str(temp_output)
            ]
            
            self._console.print(f"[blue]Running FFmpeg conversion...[/blue]")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Move temp file to final location
                if output_path.exists():
                    output_path.unlink()
                temp_output.rename(output_path)
                
                self._console.print(f"[green]✓ Video converted successfully to {output_path}[/green]")
                # Remove the original file
                try:
                    input_path.unlink()
                except Exception:
                    pass
                return True
            else:
                self._console.print(f"[red]✗ FFmpeg conversion failed: {result.stderr}[/red]")
                # Clean up temp file
                if temp_output.exists():
                    temp_output.unlink()
                return False
                
        except Exception as e:
            self._console.print(f"[red]Error during video conversion: {e}[/red]")
            return False
    
    async def _get_page_with_playwright(self, url: str) -> tuple[Optional[str], Optional[str]]:
        """Get Instagram page content using Playwright with proper browser simulation.
        
        Returns:
            tuple: (video_url, page_content) or (None, None) if failed
        """
        try:
            self._console.print("[blue]Starting browser simulation...[/blue]")
            
            async with async_playwright() as p:
                self._console.print("[blue]Launching Chromium browser...[/blue]")
                
                # Try to launch browser with more detailed error handling
                try:
                    browser = await p.chromium.launch(
                        headless=True,
                        args=[
                            '--no-sandbox',
                            '--disable-setuid-sandbox',
                            '--disable-dev-shm-usage',
                            '--disable-accelerated-2d-canvas',
                            '--no-first-run',
                            '--no-zygote',
                            '--disable-gpu',
                            '--disable-web-security',
                            '--disable-features=VizDisplayCompositor'
                        ]
                    )
                    self._console.print("[green]✓ Browser launched successfully (headless)[/green]")
                except Exception as browser_error:
                    self._console.print(f"[yellow]Headless browser launch failed: {browser_error}[/yellow]")
                    self._console.print("[blue]Trying non-headless mode...[/blue]")
                    try:
                        browser = await p.chromium.launch(
                            headless=False,
                            args=[
                                '--no-sandbox',
                                '--disable-setuid-sandbox',
                                '--disable-dev-shm-usage',
                                '--disable-accelerated-2d-canvas',
                                '--no-first-run',
                                '--no-zygote',
                                '--disable-gpu',
                                '--disable-web-security',
                                '--disable-features=VizDisplayCompositor'
                            ]
                        )
                        self._console.print("[green]✓ Browser launched successfully (non-headless)[/green]")
                    except Exception as browser_error2:
                        self._console.print(f"[red]✗ Failed to launch browser in both modes: {browser_error2}[/red]")
                        return None, None
                
                try:
                    context = await browser.new_context(
                        user_agent=INSTAGRAM_HEADERS["User-Agent"],
                        viewport={'width': 1920, 'height': 1080}
                    )
                    self._console.print("[green]✓ Browser context created[/green]")
                except Exception as context_error:
                    self._console.print(f"[red]✗ Failed to create browser context: {context_error}[/red]")
                    await browser.close()
                    return None, None
                
                try:
                    page = await context.new_page()
                    self._console.print("[green]✓ New page created[/green]")
                except Exception as page_error:
                    self._console.print(f"[red]✗ Failed to create new page: {page_error}[/red]")
                    await browser.close()
                    return None, None
                
                # Set extra headers
                try:
                    await page.set_extra_http_headers(INSTAGRAM_HEADERS)
                    self._console.print("[blue]Headers set, navigating to page...[/blue]")
                except Exception as header_error:
                    self._console.print(f"[yellow]Warning: Failed to set headers: {header_error}[/yellow]")
                
                # Navigate to the page
                try:
                    await page.goto(url, wait_until='networkidle', timeout=30000)
                    self._console.print("[green]✓ Page loaded successfully[/green]")
                except Exception as nav_error:
                    self._console.print(f"[yellow]Warning: Navigation timeout or error: {nav_error}[/yellow]")
                    # Try with a shorter timeout
                    try:
                        await page.goto(url, wait_until='domcontentloaded', timeout=15000)
                        self._console.print("[green]✓ Page loaded with shorter timeout[/green]")
                    except Exception as nav_error2:
                        self._console.print(f"[red]✗ Failed to navigate to page: {nav_error2}[/red]")
                        await browser.close()
                        return None, None
                
                # Wait for content to load
                try:
                    await page.wait_for_timeout(3000)
                    self._console.print("[blue]Waiting for content to load...[/blue]")
                except Exception as wait_error:
                    self._console.print(f"[yellow]Warning: Wait timeout: {wait_error}[/yellow]")
                
                # Try to find video elements
                video_selectors = [
                    'video[src]',
                    'video source[src]',
                    'meta[property="og:video"]',
                    'meta[property="og:video:url"]',
                    'meta[name="twitter:player:stream"]'
                ]
                
                self._console.print("[blue]Searching for video elements...[/blue]")
                for selector in video_selectors:
                    try:
                        if selector.startswith('meta'):
                            video_url = await page.get_attribute(selector, 'content')
                            if video_url:
                                self._console.print(f"[green]✓ Found video URL via meta tag: {selector}[/green]")
                                page_content = await page.content()
                                await browser.close()
                                return video_url, page_content
                        else:
                            video_url = await page.get_attribute(selector, 'src')
                            if video_url:
                                self._console.print(f"[green]✓ Found video URL via element: {selector}[/green]")
                                page_content = await page.content()
                                await browser.close()
                                return video_url, page_content
                    except Exception as selector_error:
                        continue
                
                # Try to extract from page source
                try:
                    page_content = await page.content()
                    self._console.print("[blue]Extracting page content for pattern matching...[/blue]")
                except Exception as content_error:
                    self._console.print(f"[red]✗ Failed to get page content: {content_error}[/red]")
                    await browser.close()
                    return None, None
                
                # Look for video URLs in the page source
                video_patterns = [
                    r'"video_url":"([^"]+)"',
                    r'"video_url":"([^"]+)"',
                    r'"contentUrl":"([^"]+\.mp4[^"]*)"',
                    r'"contentUrl":"([^"]+\.webm[^"]*)"',
                    r'<video[^>]+src="([^"]+)"',
                    r'<source[^>]+src="([^"]+)"'
                ]
                
                for pattern in video_patterns:
                    matches = re.findall(pattern, page_content)
                    for match in matches:
                        video_url = match.replace('\\u0026', '&')
                        if video_url.startswith('http'):
                            self._console.print(f"[green]✓ Found video URL via pattern matching[/green]")
                            await browser.close()
                            return video_url, page_content
                
                self._console.print("[yellow]No video URL found in page content[/yellow]")
                await browser.close()
                return None, page_content
                
        except Exception as e:
            self._console.print(f"[red]✗ Playwright extraction failed: {e}[/red]")
            return None, None
    
    async def _get_video_url_direct(self, url: str) -> Optional[str]:
        """Try to get video URL directly using HTTP requests."""
        try:
            response = await self.session.get(url)
            response.raise_for_status()
            
            content = response.text
            
            # Look for video URLs in the response
            video_patterns = [
                r'"video_url":"([^"]+)"',
                r'"contentUrl":"([^"]+\.mp4[^"]*)"',
                r'"contentUrl":"([^"]+\.webm[^"]*)"',
                r'<video[^>]+src="([^"]+)"',
                r'<source[^>]+src="([^"]+)"',
                r'<meta[^>]+property="og:video"[^>]+content="([^"]+)"',
                r'<meta[^>]+property="og:video:url"[^>]+content="([^"]+)"'
            ]
            
            for pattern in video_patterns:
                matches = re.findall(pattern, content)
                for match in matches:
                    video_url = match.replace('\\u0026', '&')
                    if video_url.startswith('http'):
                        return video_url
            
            return None
            
        except Exception as e:
            self._console.print(f"[yellow]Warning: Direct extraction failed: {e}[/yellow]")
            return None
    
    async def download_video(self, url: str, output_path: Path) -> bool:
        """
        Download Instagram video with enhanced error handling and multiple extraction methods.
        
        Args:
            url: Instagram post URL
            output_path: Path where video should be saved
            
        Returns:
            bool: True if download successful, False otherwise
        """
        try:
            # Normalize URL
            normalized_url = self._normalize_url(url)
            self._console.print(f"[blue]Processing Instagram URL: {normalized_url}[/blue]")
            
            # Extract post ID for logging
            post_id = self._extract_post_id(normalized_url)
            if post_id:
                self._console.print(f"[blue]Post ID: {post_id}[/blue]")
            
            # Try multiple methods to get video URL and metadata
            video_url = None
            page_content = None
            
            # Method 1: Try direct HTTP extraction first (faster)
            self._console.print("[blue]Trying direct extraction...[/blue]")
            try:
                response = await self.session.get(normalized_url)
                response.raise_for_status()
                page_content = response.text
                video_url = await self._get_video_url_direct(normalized_url)
            except Exception as e:
                self._console.print(f"[yellow]Direct extraction failed: {e}[/yellow]")
            
            # Method 2: If direct fails, try Playwright (more reliable but slower)
            if not video_url:
                self._console.print("[blue]Direct extraction failed, trying browser simulation...[/blue]")
                video_url, page_content = await self._get_page_with_playwright(normalized_url)
            
            if not video_url:
                raise ValueError("Could not extract video URL from Instagram post. The post might be private, deleted, or not contain a video.")
            
            self._console.print(f"[green]Found video URL: {video_url[:100]}...[/green]")
            
            # Extract metadata if we have page content
            metadata = {}
            if page_content:
                metadata = self._extract_metadata(page_content)
                if metadata.get('creator'):
                    self._console.print(f"[blue]Creator: {metadata['creator']}[/blue]")
                if metadata.get('title'):
                    self._console.print(f"[blue]Title: {metadata['title']}[/blue]")
            
            # Generate filename if output_path is a directory or generic name
            if output_path.is_dir() or output_path.name in ['out.mp4', 'video.mp4', 'instagram_video.mp4']:
                filename = self._generate_filename(metadata, post_id)
                output_path = output_path / filename
                self._console.print(f"[blue]Generated filename: {filename}[/blue]")
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Download the video with progress
            filename = output_path.name
            download_with_progress(video_url, output_path, filename)
            
            # Check if download was successful
            if not output_path.exists() or output_path.stat().st_size == 0:
                raise RuntimeError("Download failed - file is empty or doesn't exist")
            
            # Detect video codec and handle VP9 conversion
            if self.auto_convert_vp9:
                codec = self._detect_video_codec(output_path)
                if codec:
                    self._console.print(f"[blue]Detected video codec: {codec}[/blue]")
                    
                    if codec.lower() in ['vp9', 'vp8']:
                        self._console.print("[yellow]VP9/VP8 codec detected. Converting to H.264 for better compatibility...[/yellow]")
                        
                        # Create temporary path for conversion
                        temp_path = output_path.with_suffix('.temp' + output_path.suffix)
                        
                        # Convert the video
                        if self._convert_video_to_h264(output_path, temp_path):
                            # Move converted file to final location
                            temp_path.replace(output_path)
                        else:
                            self._console.print("[yellow]Conversion failed, keeping original file[/yellow]")
                    else:
                        self._console.print(f"[green]✓ Video uses {codec} codec - no conversion needed[/green]")
            
            return True
            
        except Exception as e:
            self._console.print(f"[red]Error downloading Instagram video: {e}[/red]")
            return False

async def download_instagram_video(url: str, out: Path, auto_convert_vp9: bool = True) -> None:
    """
    Download a video from Instagram with enhanced error handling.
    
    Args:
        url: Instagram post URL
        out: Output file path
        auto_convert_vp9: Whether to automatically convert VP9 videos to H.264
    """
    async with InstagramDownloader(auto_convert_vp9=auto_convert_vp9) as downloader:
        success = await downloader.download_video(url, out)
        if not success:
            raise RuntimeError("Failed to download Instagram video. Please check the URL and try again.")
