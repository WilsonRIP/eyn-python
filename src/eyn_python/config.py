from __future__ import annotations

from pydantic import BaseModel, Field
from pathlib import Path

class GlobalSettings(BaseModel):
    default_output: Path = Field(default_factory=lambda: Path.cwd() / "out")
    overwrite: bool = False

class DownloadSettings(BaseModel):
    # More flexible default: best video+audio with fallback to single best
    format: str = "bv*+ba/b"
    playlist: bool = False
    metadata: bool = True
    embed_thumbnail: bool = True
    concurrent_fragments: int = 8

class ConvertVideoSettings(BaseModel):
    crf: int = 23
    preset: str = "medium"
    tune: str | None = None
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    audio_bitrate: str | None = "192k"

class ConvertSettings(BaseModel):
    to: str
    recursive: bool = False
    output_dir: Path | None = None
    video: ConvertVideoSettings = Field(default_factory=ConvertVideoSettings)

class AISettings(BaseModel):
    """AI model configuration settings."""
    api_key: str = Field(
        default="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiMDVlNjllMDgtN2U3ZS00NzYxLTk5MTYtZTIyMmEwNTYwODVlIiwidHlwZSI6ImFwaV90b2tlbiJ9.WVM1RLSNAmEN0cTcmIF6I86COlus5B4abY1f6YIHRuQ",
        description="Eden AI API key for AI services"
    )
    default_provider: str = Field(default="picsart", description="Default AI provider for background removal")
    timeout: int = Field(default=30, description="API request timeout in seconds")
    max_retries: int = Field(default=3, description="Maximum number of retry attempts")
    save_results_locally: bool = Field(default=True, description="Save AI processing results to local files")


