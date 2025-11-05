"""
Configuration Management Module
Handles API keys, settings, and configuration
"""

import os
from typing import Optional
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    # Load .env file from the project root
    # This will only load if the file exists and won't raise errors
    load_dotenv()
except ImportError:
    # python-dotenv not installed, silently continue
    # Environment variables can still be set manually or via system
    pass


@dataclass
class OCRConfig:
    """OCR configuration settings"""
    api_url: str
    api_token: str


@dataclass
class LLMConfig:
    """LLM configuration settings"""
    api_key: str
    api_base: str = "https://api.openai.com/v1"
    model: str = "gpt-4"


class Config:
    """Main configuration class"""

    def __init__(self):
        self.ocr_config = self._load_ocr_config()
        self.llm_config = self._load_llm_config()

    def _load_ocr_config(self) -> OCRConfig:
        """Load OCR configuration from environment variables"""
        api_url = os.getenv("PADDLEOCR_API_URL")
        api_token = os.getenv("PADDLEOCR_API_TOKEN")

        # Note: Both are now required - no defaults for security
        return OCRConfig(api_url=api_url, api_token=api_token)

    def _load_llm_config(self) -> LLMConfig:
        """Load LLM configuration from environment variables"""
        api_key = os.getenv("OPENAI_API_KEY")
        api_base = os.getenv("OPENAI_API_BASE")
        model = os.getenv("OPENAI_MODEL")

        # Provide defaults for non-sensitive settings
        if not api_base:
            api_base = "https://api.openai.com/v1"
        if not model:
            model = "gpt-4"

        return LLMConfig(api_key=api_key, api_base=api_base, model=model)

    def validate(self) -> tuple[bool, list[str]]:
        """
        Validate configuration

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        if not self.ocr_config.api_url:
            errors.append("OCR API URL not configured")

        if not self.ocr_config.api_token:
            errors.append("OCR API token not configured")

        if not self.llm_config.api_key:
            errors.append("OpenAI API key not configured (set OPENAI_API_KEY environment variable)")

        return len(errors) == 0, errors


# Global config instance
config = Config()
