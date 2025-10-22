"""
AI Models and API Integration for EYN Python CLI

This module provides AI-powered features including background removal,
image enhancement, and other AI model integrations.
"""

import requests
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum

from eyn_python.logging import get_logger
from eyn_python.config import AISettings

logger = get_logger(__name__)


class AIProvider(Enum):
    """Supported AI providers for different tasks."""
    PICSART = "picsart"
    REMOVE_BG = "remove_bg"
    EDEN_AI = "eden_ai"


@dataclass
class AIBackgroundRemovalResult:
    """Result from AI background removal operation."""
    success: bool
    image_url: Optional[str] = None
    local_path: Optional[str] = None
    error_message: Optional[str] = None
    provider: Optional[str] = None
    processing_time: Optional[float] = None


@dataclass
class AIModelConfig:
    """Configuration for AI models and providers."""
    api_key: str
    base_url: str
    timeout: int = 30
    max_retries: int = 3


class AIBackgroundRemoval:
    """AI-powered background removal service."""
    
    def __init__(self, api_key: str):
        """
        Initialize the AI background removal service.
        
        Args:
            api_key: Eden AI API key for authentication
        """
        self.api_key = api_key
        self.base_url = "https://api.edenai.run/v2/image/background_removal"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def remove_background_from_url(
        self, 
        image_url: str, 
        provider: str = "picsart"
    ) -> AIBackgroundRemovalResult:
        """
        Remove background from an image using URL.
        
        Args:
            image_url: URL of the image to process
            provider: AI provider to use (default: picsart)
            
        Returns:
            AIBackgroundRemovalResult with processed image URL or error
        """
        try:
            logger.info(f"Starting background removal for URL: {image_url}")
            
            payload = {
                "providers": provider,
                "file_url": image_url
            }
            
            response = requests.post(
                self.base_url,
                json=payload,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if provider in result and 'image_resource_url' in result[provider]:
                    image_resource_url = result[provider]['image_resource_url']
                    logger.info(f"Background removal successful: {image_resource_url}")
                    
                    return AIBackgroundRemovalResult(
                        success=True,
                        image_url=image_resource_url,
                        provider=provider
                    )
                else:
                    error_msg = f"Unexpected response format from {provider}"
                    logger.error(error_msg)
                    return AIBackgroundRemovalResult(
                        success=False,
                        error_message=error_msg,
                        provider=provider
                    )
            else:
                error_msg = f"API request failed with status {response.status_code}: {response.text}"
                logger.error(error_msg)
                return AIBackgroundRemovalResult(
                    success=False,
                    error_message=error_msg,
                    provider=provider
                )
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Network error during background removal: {str(e)}"
            logger.error(error_msg)
            return AIBackgroundRemovalResult(
                success=False,
                error_message=error_msg,
                provider=provider
            )
        except Exception as e:
            error_msg = f"Unexpected error during background removal: {str(e)}"
            logger.error(error_msg)
            return AIBackgroundRemovalResult(
                success=False,
                error_message=error_msg,
                provider=provider
            )
    
    def remove_background_from_file(
        self, 
        file_path: str, 
        provider: str = "picsart",
        output_path: Optional[str] = None
    ) -> AIBackgroundRemovalResult:
        """
        Remove background from a local image file.
        
        Args:
            file_path: Path to the local image file
            provider: AI provider to use (default: picsart)
            output_path: Optional path to save the result locally
            
        Returns:
            AIBackgroundRemovalResult with processed image info
        """
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                return AIBackgroundRemovalResult(
                    success=False,
                    error_message=f"File not found: {file_path}"
                )
            
            logger.info(f"Starting background removal for file: {file_path}")
            
            # Convert local file to base64 data URL for API processing
            import base64
            
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            # Encode to base64
            file_base64 = base64.b64encode(file_content).decode('utf-8')
            
            # Determine MIME type based on file extension
            file_extension = file_path.suffix.lower()
            if file_extension in ['.jpg', '.jpeg']:
                mime_type = 'image/jpeg'
            elif file_extension == '.png':
                mime_type = 'image/png'
            elif file_extension == '.webp':
                mime_type = 'image/webp'
            else:
                mime_type = 'image/jpeg'  # Default fallback
            
            # Create the data URL
            data_url = f"data:{mime_type};base64,{file_base64}"
            
            # Use the same API call as URL method but with data URL
            payload = {
                "providers": provider,
                "file_url": data_url
            }
            
            response = requests.post(
                self.base_url,
                json=payload,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                if provider in result and 'image_resource_url' in result[provider]:
                    image_resource_url = result[provider]['image_resource_url']
                    logger.info(f"Background removal successful: {image_resource_url}")
                    
                    return AIBackgroundRemovalResult(
                        success=True,
                        image_url=image_resource_url,
                        provider=provider
                    )
                else:
                    error_msg = f"Unexpected response format from {provider}"
                    logger.error(error_msg)
                    return AIBackgroundRemovalResult(
                        success=False,
                        error_message=error_msg,
                        provider=provider
                    )
            else:
                error_msg = f"API request failed with status {response.status_code}: {response.text}"
                logger.error(error_msg)
                return AIBackgroundRemovalResult(
                    success=False,
                    error_message=error_msg,
                    provider=provider
                )
            
        except Exception as e:
            error_msg = f"Error processing local file: {str(e)}"
            logger.error(error_msg)
            return AIBackgroundRemovalResult(
                success=False,
                error_message=error_msg
            )


class AIModelManager:
    """Manager for different AI models and providers."""
    
    def __init__(self, config: AIModelConfig):
        """
        Initialize the AI model manager.
        
        Args:
            config: AI model configuration
        """
        self.config = config
        self.background_removal = AIBackgroundRemoval(config.api_key)
    
    def get_available_providers(self) -> List[str]:
        """Get list of available AI providers."""
        return ["picsart", "remove_bg", "clipdrop"]
    
    def get_provider_info(self, provider: str) -> Dict[str, Any]:
        """Get information about a specific provider."""
        provider_info = {
            "picsart": {
                "name": "PicsArt",
                "description": "High-quality background removal with good edge detection",
                "supported_formats": ["jpg", "jpeg", "png", "webp"],
                "max_file_size": "10MB"
            },
            "remove_bg": {
                "name": "Remove.bg",
                "description": "Professional background removal service",
                "supported_formats": ["jpg", "jpeg", "png"],
                "max_file_size": "12MB"
            },
            "clipdrop": {
                "name": "Clipdrop",
                "description": "AI-powered image editing and background removal",
                "supported_formats": ["jpg", "jpeg", "png", "webp"],
                "max_file_size": "25MB"
            }
        }
        
        return provider_info.get(provider, {
            "name": provider,
            "description": "Unknown provider",
            "supported_formats": [],
            "max_file_size": "Unknown"
        })


def create_ai_manager(api_key: str) -> AIModelManager:
    """
    Create an AI model manager instance.
    
    Args:
        api_key: Eden AI API key
        
    Returns:
        Configured AIModelManager instance
    """
    config = AIModelConfig(
        api_key=api_key,
        base_url="https://api.edenai.run/v2"
    )
    return AIModelManager(config)


def get_default_ai_manager() -> AIModelManager:
    """
    Get a default AI manager instance using configuration from environment variables.

    Raises:
        ValueError: If EDEN_AI_API_KEY is not set in environment

    Returns:
        Configured AIModelManager instance
    """
    settings = AISettings()
    settings.validate_api_key()
    return create_ai_manager(settings.api_key)
