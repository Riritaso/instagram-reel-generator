"""Main CLI interface for Instagram Reel Generator."""

import sys
from pathlib import Path
import click
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

from .config import Config
from .script_parser import ScriptParser
from .image_generator import ImageGenerator
from .video_composer import VideoComposer
from .utils import (
    validate_script_path,
    ensure_output_path,
    print_banner,
    print_summary
)


@click.command()
@click.argument('script_path', type=click.Path(exists=True))
@click.option(
    '--config', '-c',
    type=click.Path(exists=True),
    help='Path to configuration file (default: config/config.yaml)'
)
@click.option(
    '--output', '-o',
    type=click.Path(),
    help='Output video path (default: auto-generated from script title)'
)
@click.option(
    '--preview',
    is_flag=True,
    help='Generate images only, skip video creation'
)
@click.option(
    '--skip-video',
    is_flag=True,
    help='Skip video generation (same as --preview)'
)
def main(script_path: str, config: str, output: str, preview: bool, skip_video: bool):
    """Generate Instagram Reels from text scripts using Gemini API.

    SCRIPT_PATH: Path to the script file (.txt)

    Example:
        python src/main.py scripts/sample_script.txt

        python src/main.py scripts/sample_script.txt --preview

        python src/main.py scripts/sample_script.txt -o output/my_reel.mp4
    """
    try:
        # Print banner
        print_banner()

        # Load configuration
        print("Loading configuration...")
        try:
            app_config = Config(config)
        except ValueError as e:
            click.echo(f"✗ Configuration error: {e}", err=True)
            click.echo("\nPlease ensure you have:")
            click.echo("1. Created a .env file from .env.example")
            click.echo("2. Set your GEMINI_API_KEY in the .env file")
            sys.exit(1)

        # Validate script path
        script_path_obj = validate_script_path(script_path)
        print(f"✓ Script file: {script_path_obj}")

        # Parse script
        print("\nParsing script...")
        parser = ScriptParser()
        metadata, scenes = parser.parse(str(script_path_obj))
        print(f"✓ Found {len(scenes)} scenes")

        # Print summary
        print_summary(metadata, scenes)

        # Initialize image generator
        print("Initializing image generator...")
        image_gen = ImageGenerator(app_config)
        print("✓ Gemini API configured")

        # Generate images
        print(f"\nGenerating images (this may take a few minutes)...\n")

        image_paths = []
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
        ) as progress:
            task = progress.add_task("Generating images...", total=len(scenes))

            def progress_callback(current, total, message):
                progress.update(task, completed=current, description=message)

            image_paths = image_gen.generate_all_images(scenes, progress_callback)

        # Check results
        successful = sum(1 for path in image_paths if path is not None)
        print(f"\n✓ Generated {successful}/{len(scenes)} images")

        if successful == 0:
            click.echo("\n✗ No images were generated. Cannot create video.", err=True)
            sys.exit(1)

        # Stop here if preview mode
        if preview or skip_video:
            print("\n✓ Preview mode: Images saved to output/images/")
            print("   Run without --preview to create video")
            return

        # Initialize video composer
        print("\nInitializing video composer...")
        video_comp = VideoComposer(app_config)

        # Get video info
        video_info = video_comp.get_video_info(image_paths, scenes)

        # Determine output path
        if output:
            output_path = Path(output)
        else:
            output_path = app_config.get_video_output_path(metadata.title)

        output_path = ensure_output_path(str(output_path), output_path)

        # Print video info summary
        print_summary(metadata, scenes, video_info)

        # Create video
        success = video_comp.create_video(
            image_paths,
            scenes,
            output_path,
            metadata.transition_type
        )

        if success:
            print(f"\n{'=' * 60}")
            print("✓ SUCCESS!")
            print(f"{'=' * 60}")
            print(f"Video saved to: {output_path}")
            print(f"Duration: {video_info['total_duration']:.1f} seconds")
            print(f"Resolution: {video_info['resolution']}")
            print(f"{'=' * 60}\n")
        else:
            click.echo("\n✗ Failed to create video", err=True)
            sys.exit(1)

    except FileNotFoundError as e:
        click.echo(f"✗ File not found: {e}", err=True)
        sys.exit(1)
    except ValueError as e:
        click.echo(f"✗ Invalid input: {e}", err=True)
        sys.exit(1)
    except KeyboardInterrupt:
        click.echo("\n\n✗ Cancelled by user", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"\n✗ Unexpected error: {e}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
