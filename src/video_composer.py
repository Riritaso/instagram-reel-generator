"""Video composition using MoviePy."""

from pathlib import Path
from typing import List, Optional
from moviepy.editor import ImageClip, concatenate_videoclips, CompositeVideoClip
from moviepy.video.fx.fadein import fadein
from moviepy.video.fx.fadeout import fadeout

from .config import Config
from .script_parser import SceneConfig


class VideoComposer:
    """Compose video from images using MoviePy."""

    def __init__(self, config: Config):
        """Initialize the video composer.

        Args:
            config: Application configuration
        """
        self.config = config

    def create_video(
        self,
        image_paths: List[Optional[Path]],
        scenes: List[SceneConfig],
        output_path: Path,
        transition_type: str = "fade"
    ) -> bool:
        """Create a video from images.

        Args:
            image_paths: List of paths to images (None for skipped scenes)
            scenes: List of SceneConfig objects
            output_path: Path to save the output video
            transition_type: Type of transition between clips

        Returns:
            True if successful, False otherwise
        """
        try:
            # Filter out None paths and get corresponding scenes
            valid_clips_data = [
                (path, scene) for path, scene in zip(image_paths, scenes)
                if path is not None and path.exists()
            ]

            if not valid_clips_data:
                print("✗ No valid images to create video")
                return False

            print(f"\nCreating video from {len(valid_clips_data)} images...")

            # Create clips
            clips = []
            for i, (image_path, scene) in enumerate(valid_clips_data):
                print(f"  Processing clip {i + 1}/{len(valid_clips_data)}: {image_path.name}")

                # Create image clip
                clip = ImageClip(str(image_path), duration=scene.duration)

                # Resize to exact dimensions if needed
                clip = clip.resize((self.config.reel_width, self.config.reel_height))

                # Apply transitions
                if transition_type == "fade":
                    # Fade in at the start (except for first clip)
                    if i > 0:
                        clip = fadein(clip, self.config.transition_duration)

                    # Fade out at the end (except for last clip)
                    if i < len(valid_clips_data) - 1:
                        clip = fadeout(clip, self.config.transition_duration)

                clips.append(clip)

            # Concatenate clips
            print("\nConcatenating clips...")
            final_video = concatenate_videoclips(clips, method="compose")

            # Set FPS
            final_video = final_video.set_fps(self.config.default_fps)

            # Write video file
            print(f"\nEncoding video to {output_path}...")
            final_video.write_videofile(
                str(output_path),
                codec=self.config.video_codec,
                bitrate=self.config.video_bitrate,
                fps=self.config.default_fps,
                audio=False,  # No audio for now
                verbose=False,
                logger=None
            )

            # Clean up
            final_video.close()
            for clip in clips:
                clip.close()

            print(f"\n✓ Video created successfully: {output_path}")
            return True

        except Exception as e:
            print(f"\n✗ Error creating video: {str(e)}")

            # Check for FFmpeg
            if "ffmpeg" in str(e).lower():
                print("\n⚠️  FFmpeg may not be installed or not in PATH")
                print("   Install FFmpeg: https://ffmpeg.org/download.html")

            return False

    def get_video_info(self, image_paths: List[Optional[Path]], scenes: List[SceneConfig]) -> dict:
        """Get information about the video that would be created.

        Args:
            image_paths: List of paths to images
            scenes: List of SceneConfig objects

        Returns:
            Dictionary with video information
        """
        valid_scenes = [
            scene for path, scene in zip(image_paths, scenes)
            if path is not None and path.exists()
        ]

        total_duration = sum(scene.duration for scene in valid_scenes)

        return {
            "total_scenes": len(scenes),
            "valid_scenes": len(valid_scenes),
            "skipped_scenes": len(scenes) - len(valid_scenes),
            "total_duration": total_duration,
            "resolution": f"{self.config.reel_width}x{self.config.reel_height}",
            "fps": self.config.default_fps
        }
