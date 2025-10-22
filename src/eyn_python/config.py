from __future__ import annotations

import os
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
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

class AISettings(BaseSettings):
    """AI model configuration settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="EDEN_AI_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_key: str = Field(
        default="",
        description="Eden AI API key for AI services. Set via EDEN_AI_API_KEY environment variable."
    )
    default_provider: str = Field(
        default="picsart",
        description="Default AI provider for background removal"
    )
    timeout: int = Field(
        default=30,
        description="API request timeout in seconds"
    )
    max_retries: int = Field(
        default=3,
        description="Maximum number of retry attempts"
    )
    save_results_locally: bool = Field(
        default=True,
        description="Save AI processing results to local files"
    )

    def validate_api_key(self) -> None:
        """Validate that API key is configured."""
        if not self.api_key or self.api_key == "":
            raise ValueError(
                "Eden AI API key is not configured. "
                "Please set the EDEN_AI_API_KEY environment variable or create a .env file. "
                "See .env.example for template."
            )


