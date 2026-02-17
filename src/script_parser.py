"""Script parser for Instagram Reel Generator."""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Optional


@dataclass
class ScriptMetadata:
    """Metadata for the script."""
    title: str = "Untitled"
    duration_per_scene: float = 3.0
    transition_type: str = "fade"


@dataclass
class SceneConfig:
    """Configuration for a single scene."""
    scene_number: int
    prompt: str
    duration: float


class ScriptParser:
    """Parser for text-based script files."""

    def parse(self, script_path: str) -> Tuple[ScriptMetadata, List[SceneConfig]]:
        """Parse a script file.

        Args:
            script_path: Path to the script file

        Returns:
            Tuple of (metadata, list of scenes)

        Raises:
            FileNotFoundError: If script file doesn't exist
            ValueError: If script format is invalid
        """
        path = Path(script_path)
        if not path.exists():
            raise FileNotFoundError(f"Script file not found: {script_path}")

        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        metadata = ScriptMetadata()
        scenes = []

        current_section = None
        current_scene_data = {}
        scene_number = 0

        for line_num, line in enumerate(lines, 1):
            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Section markers
            if line.startswith("===") and line.endswith("==="):
                # Save previous scene if exists
                if current_section and current_section.startswith("SCENE") and current_scene_data:
                    scenes.append(self._create_scene(scene_number, current_scene_data, metadata))
                    current_scene_data = {}

                # Parse section type
                section_content = line.strip("= ").strip()

                if section_content == "METADATA":
                    current_section = "METADATA"
                elif section_content.startswith("SCENE"):
                    current_section = section_content
                    scene_number += 1
                elif section_content == "END":
                    current_section = "END"
                    break
                else:
                    raise ValueError(f"Unknown section at line {line_num}: {section_content}")

                continue

            # Parse section content
            if current_section == "METADATA":
                metadata = self._parse_metadata_line(line, metadata)
            elif current_section and current_section.startswith("SCENE"):
                current_scene_data = self._parse_scene_line(line, current_scene_data)

        # Add last scene if exists
        if current_section and current_section.startswith("SCENE") and current_scene_data:
            scenes.append(self._create_scene(scene_number, current_scene_data, metadata))

        if not scenes:
            raise ValueError("No scenes found in script")

        return metadata, scenes

    def _parse_metadata_line(self, line: str, metadata: ScriptMetadata) -> ScriptMetadata:
        """Parse a metadata line.

        Args:
            line: Line content
            metadata: Current metadata object

        Returns:
            Updated metadata object
        """
        if ":" not in line:
            return metadata

        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip()

        if key == "title":
            metadata.title = value
        elif key == "duration_per_scene":
            try:
                metadata.duration_per_scene = float(value)
            except ValueError:
                pass  # Keep default
        elif key == "transition_type":
            metadata.transition_type = value

        return metadata

    def _parse_scene_line(self, line: str, scene_data: dict) -> dict:
        """Parse a scene configuration line.

        Args:
            line: Line content
            scene_data: Current scene data dictionary

        Returns:
            Updated scene data dictionary
        """
        if ":" not in line:
            return scene_data

        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip()

        if key == "prompt":
            scene_data["prompt"] = value
        elif key == "duration":
            try:
                scene_data["duration"] = float(value)
            except ValueError:
                pass  # Will use default

        return scene_data

    def _create_scene(self, scene_number: int, scene_data: dict, metadata: ScriptMetadata) -> SceneConfig:
        """Create a SceneConfig from scene data.

        Args:
            scene_number: Scene number
            scene_data: Scene data dictionary
            metadata: Script metadata (for defaults)

        Returns:
            SceneConfig object

        Raises:
            ValueError: If required fields are missing
        """
        if "prompt" not in scene_data:
            raise ValueError(f"Scene {scene_number} is missing required 'prompt' field")

        return SceneConfig(
            scene_number=scene_number,
            prompt=scene_data["prompt"],
            duration=scene_data.get("duration", metadata.duration_per_scene)
        )
