"""Utility functions for Instagram Reel Generator."""

from pathlib import Path
from typing import Optional


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human-readable string.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted string (e.g., "1m 30s" or "45s")
    """
    if seconds < 60:
        return f"{seconds:.1f}s"

    minutes = int(seconds // 60)
    remaining_seconds = seconds % 60

    if remaining_seconds > 0:
        return f"{minutes}m {remaining_seconds:.1f}s"
    else:
        return f"{minutes}m"


def validate_script_path(script_path: str) -> Path:
    """Validate script file path.

    Args:
        script_path: Path to script file

    Returns:
        Path object

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is not a text file
    """
    path = Path(script_path)

    if not path.exists():
        raise FileNotFoundError(f"Script file not found: {script_path}")

    if not path.is_file():
        raise ValueError(f"Not a file: {script_path}")

    if path.suffix.lower() not in ['.txt', '.text']:
        raise ValueError(f"Script file must be a .txt file, got: {path.suffix}")

    return path


def ensure_output_path(output_path: Optional[str], default_path: Path) -> Path:
    """Ensure output path is valid and create parent directories.

    Args:
        output_path: User-specified output path (or None)
        default_path: Default path to use if output_path is None

    Returns:
        Path object for output
    """
    if output_path:
        path = Path(output_path)
    else:
        path = default_path

    # Create parent directory if it doesn't exist
    path.parent.mkdir(parents=True, exist_ok=True)

    return path


def print_banner():
    """Print application banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║     Instagram Reel Auto Generator                        ║
║     Powered by Gemini API (Imagen 3)                     ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_summary(metadata, scenes, video_info=None):
    """Print summary of script and video information.

    Args:
        metadata: ScriptMetadata object
        scenes: List of SceneConfig objects
        video_info: Optional dictionary with video information
    """
    print("\n" + "=" * 60)
    print(f"Script: {metadata.title}")
    print("=" * 60)
    print(f"Total scenes: {len(scenes)}")
    print(f"Default duration: {metadata.duration_per_scene}s")
    print(f"Transition type: {metadata.transition_type}")

    if video_info:
        print("\n" + "-" * 60)
        print("Video Information:")
        print("-" * 60)
        print(f"Valid scenes: {video_info['valid_scenes']}/{video_info['total_scenes']}")
        if video_info['skipped_scenes'] > 0:
            print(f"Skipped scenes: {video_info['skipped_scenes']}")
        print(f"Total duration: {format_duration(video_info['total_duration'])}")
        print(f"Resolution: {video_info['resolution']}")
        print(f"FPS: {video_info['fps']}")

    print("=" * 60 + "\n")
