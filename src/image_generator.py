"""Image generation using Gemini API (Imagen 3)."""

import time
from pathlib import Path
from typing import Optional
import google.generativeai as genai
from tenacity import retry, stop_after_attempt, wait_exponential
from PIL import Image
import io

from .config import Config


class ImageGenerator:
    """Generate images using Gemini API with Imagen 3."""

    def __init__(self, config: Config):
        """Initialize the image generator.

        Args:
            config: Application configuration
        """
        self.config = config

        # Configure Gemini API
        genai.configure(api_key=config.gemini_api_key)

        # Initialize the model
        self.model = genai.GenerativeModel(config.model_name)

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        reraise=True
    )
    def generate_image(self, prompt: str, output_path: Path, scene_number: int) -> bool:
        """Generate a single image from a prompt.

        Args:
            prompt: Text prompt for image generation
            output_path: Path to save the generated image
            scene_number: Scene number for logging

        Returns:
            True if successful, False otherwise
        """
        try:
            # Generate image using Gemini API
            response = self.model.generate_images(
                prompt=prompt,
                number_of_images=1,
                aspect_ratio="9:16"  # Instagram Reels format
            )

            # Check if images were generated
            if not response.images:
                print(f"⚠️  Scene {scene_number}: No images generated")
                return False

            # Get the first image
            image_data = response.images[0]

            # Save the image
            # The image_data should be a PIL Image or bytes
            if hasattr(image_data, '_pil_image'):
                img = image_data._pil_image
            elif hasattr(image_data, 'save'):
                img = image_data
            else:
                # If it's bytes or other format, try to convert
                img = Image.open(io.BytesIO(image_data))

            # Resize to exact Instagram Reels dimensions
            img_resized = img.resize((self.config.reel_width, self.config.reel_height), Image.Resampling.LANCZOS)

            # Save as PNG
            img_resized.save(output_path, format='PNG')

            return True

        except Exception as e:
            error_msg = str(e)

            # Check for safety filter blocks
            if "safety" in error_msg.lower() or "blocked" in error_msg.lower():
                print(f"⚠️  Scene {scene_number}: Prompt blocked by safety filters")
                print(f"   Prompt: {prompt[:100]}...")
                return False

            # Re-raise other errors for retry
            raise

    def generate_all_images(self, scenes: list, progress_callback=None) -> list:
        """Generate images for all scenes.

        Args:
            scenes: List of SceneConfig objects
            progress_callback: Optional callback function(current, total, message)

        Returns:
            List of paths to generated images (None for failed generations)
        """
        image_paths = []
        total_scenes = len(scenes)

        for i, scene in enumerate(scenes, 1):
            if progress_callback:
                progress_callback(i, total_scenes, f"Generating scene {i}/{total_scenes}")

            output_path = self.config.get_image_output_path(scene.scene_number)

            try:
                success = self.generate_image(
                    prompt=scene.prompt,
                    output_path=output_path,
                    scene_number=scene.scene_number
                )

                if success:
                    image_paths.append(output_path)
                    print(f"✓ Scene {scene.scene_number}: Image saved to {output_path.name}")
                else:
                    image_paths.append(None)
                    print(f"✗ Scene {scene.scene_number}: Failed to generate")

            except Exception as e:
                print(f"✗ Scene {scene.scene_number}: Error - {str(e)}")
                image_paths.append(None)

            # Add delay between API calls to avoid rate limiting
            if i < total_scenes:
                time.sleep(self.config.api_call_delay)

        return image_paths
