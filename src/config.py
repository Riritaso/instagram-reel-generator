"""Configuration management for Instagram Reel Generator."""

import os
from pathlib import Path
from typing import Optional
import yaml
from dotenv import load_dotenv


class Config:
    """Application configuration manager."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration.

        Args:
            config_path: Path to config.yaml file. If None, uses default location.
        """
        # Load environment variables
        load_dotenv()

        # Set project root
        self.project_root = Path(__file__).parent.parent

        # Load config file
        if config_path is None:
            config_path = self.project_root / "config" / "config.yaml"

        self.config_data = self._load_yaml(config_path)

        # API Configuration
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not self.gemini_api_key:
            raise ValueError(
                "GEMINI_API_KEY not found in environment variables. "
                "Please create a .env file from .env.example"
            )

        # Model settings
        self.model_name = self.config_data.get("model_name", "imagen-3.0-generate-001")
        self.image_size = self.config_data.get("image_size", "1K")

        # Output directories
        self.output_image_dir = self.project_root / self.config_data.get("output_image_dir", "output/images")
        self.output_video_dir = self.project_root / self.config_data.get("output_video_dir", "output/videos")

        # Ensure output directories exist
        self.output_image_dir.mkdir(parents=True, exist_ok=True)
        self.output_video_dir.mkdir(parents=True, exist_ok=True)

        # Instagram Reels specifications
        self.reel_width = self.config_data.get("reel_width", 1080)
        self.reel_height = self.config_data.get("reel_height", 1920)
        self.default_fps = self.config_data.get("default_fps", 30)

        # API settings
        self.max_retries = self.config_data.get("max_retries", 3)
        self.retry_backoff_min = self.config_data.get("retry_backoff_min", 4)
        self.retry_backoff_max = self.config_data.get("retry_backoff_max", 10)
        self.api_call_delay = self.config_data.get("api_call_delay", 0.5)

        # Video encoding settings
        self.video_codec = self.config_data.get("video_codec", "libx264")
        self.video_bitrate = self.config_data.get("video_bitrate", "8000k")
        self.audio_codec = self.config_data.get("audio_codec", "aac")

        # Default scene settings
        self.default_scene_duration = self.config_data.get("default_scene_duration", 3.0)
        self.default_transition_type = self.config_data.get("default_transition_type", "fade")
        self.transition_duration = self.config_data.get("transition_duration", 0.5)

    def _load_yaml(self, path: Path) -> dict:
        """Load YAML configuration file.

        Args:
            path: Path to YAML file

        Returns:
            Configuration dictionary
        """
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")

        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    def get_image_output_path(self, scene_number: int) -> Path:
        """Get output path for a scene image.

        Args:
            scene_number: Scene number (1-indexed)

        Returns:
            Path object for the image file
        """
        return self.output_image_dir / f"scene_{scene_number:03d}.png"

    def get_video_output_path(self, title: str = "output") -> Path:
        """Get output path for video.

        Args:
            title: Video title (sanitized for filename)

        Returns:
            Path object for the video file
        """
        # Sanitize title for filename
        safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')

        if not safe_title:
            safe_title = "output"

        return self.output_video_dir / f"{safe_title}.mp4"
