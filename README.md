# Instagram Reel Auto Generator

Automatically generate Instagram Reels from text scripts using Google's Gemini API (Imagen 3).

## Features

- 🎨 **AI Image Generation**: Generate images using Gemini's Imagen 3 model
- 📝 **Simple Script Format**: Write scenes in plain text files
- 🎬 **Automatic Video Composition**: Combine images into Instagram Reels format
- ⚡ **Batch Processing**: Generate all images and video in one command
- 🎯 **Instagram Optimized**: Output in 1080x1920px (9:16 aspect ratio)

## Requirements

- Python 3.8 or higher
- FFmpeg (for video encoding)
- Google Gemini API key

## Installation

### 1. Install FFmpeg

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

### 2. Clone and Setup

```bash
cd ~/instagram-reel-generator
pip install -r requirements.txt
```

### 3. Configure API Key

1. Copy the environment template:
```bash
cp .env.example .env
```

2. Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)

3. Edit `.env` and add your API key:
```
GEMINI_API_KEY=your_actual_api_key_here
```

## Usage

### Basic Usage

Generate a reel from a script:
```bash
python src/main.py scripts/sample_script.txt
```

### Preview Images Only

Generate images without creating the video:
```bash
python src/main.py scripts/sample_script.txt --preview
```

### Custom Output Path

Specify where to save the video:
```bash
python src/main.py scripts/sample_script.txt -o output/my_reel.mp4
```

### Custom Configuration

Use a different config file:
```bash
python src/main.py scripts/sample_script.txt -c config/custom.yaml
```

## Script Format

Create a `.txt` file with the following format:

```
=== METADATA ===
title: My Amazing Reel
duration_per_scene: 3
transition_type: fade

=== SCENE 1 ===
prompt: A stunning sunrise over mountains, golden hour lighting, photorealistic
duration: 3.5

=== SCENE 2 ===
prompt: Close-up of coffee being poured into a cup, steam rising, cozy atmosphere
duration: 3.0

=== SCENE 3 ===
prompt: City skyline at night with twinkling lights, aerial view, cinematic
duration: 4.0

=== END ===
```

### Script Sections

- **METADATA**: Global settings for the reel
  - `title`: Name of the reel (used for output filename)
  - `duration_per_scene`: Default duration for scenes (in seconds)
  - `transition_type`: Transition effect between scenes (currently: fade)

- **SCENE N**: Individual scene configuration
  - `prompt`: Description for image generation (be specific and descriptive)
  - `duration`: How long to display this scene (optional, uses default if not specified)

- **END**: Marks the end of the script

### Tips for Writing Good Prompts

- Be specific and descriptive
- Include style keywords (e.g., "photorealistic", "cinematic", "professional photography")
- Mention lighting and atmosphere (e.g., "golden hour", "soft lighting", "moody")
- Specify camera angles if needed (e.g., "aerial view", "close-up", "wide shot")
- Keep prompts focused on a single scene or subject

## Project Structure

```
instagram-reel-generator/
├── src/
│   ├── main.py              # CLI entry point
│   ├── script_parser.py     # Script parsing logic
│   ├── image_generator.py   # Gemini API image generation
│   ├── video_composer.py    # Video composition with MoviePy
│   ├── config.py            # Configuration management
│   └── utils.py             # Utility functions
├── scripts/                 # Your script files
│   └── sample_script.txt
├── output/
│   ├── images/              # Generated images
│   └── videos/              # Final videos
├── config/
│   └── config.yaml          # Default configuration
├── .env                     # Your API keys (create from .env.example)
├── requirements.txt         # Python dependencies
└── README.md
```

## Configuration

Edit `config/config.yaml` to customize:

- Model settings (Imagen version, image size)
- Output directories
- Video encoding settings (resolution, FPS, bitrate)
- API retry settings
- Default transition effects

## Output Specifications

The generated videos are optimized for Instagram Reels:

- **Resolution**: 1080x1920 pixels (9:16 aspect ratio)
- **Format**: MP4 (H.264 codec)
- **Frame Rate**: 30 FPS
- **Bitrate**: 8000 kbps

## Troubleshooting

### "GEMINI_API_KEY not found"
- Ensure you've created a `.env` file from `.env.example`
- Check that your API key is correctly set in the `.env` file

### "FFmpeg not found"
- Install FFmpeg for your platform
- Ensure FFmpeg is in your system PATH

### "Prompt blocked by safety filters"
- Avoid violent, sexual, or controversial content
- Make prompts more general and descriptive
- Try rephrasing the prompt

### "No images were generated"
- Check your internet connection
- Verify your API key is valid
- Check Gemini API quota/limits
- Review error messages for specific issues

## API Costs

- Each image generation uses Gemini API credits
- Image size "1K" is more cost-effective than "2K"
- A 4-scene reel = 4 API calls
- Monitor your usage at [Google AI Studio](https://makersuite.google.com/)

## Examples

See the `scripts/sample_script.txt` for a complete example script.

### Quick Example

```bash
# Generate images only (preview)
python src/main.py scripts/sample_script.txt --preview

# Generate full video
python src/main.py scripts/sample_script.txt
```

## Limitations

- Maximum video length: 90 seconds (Instagram Reels limit)
- Image generation time: ~5-15 seconds per image
- Safety filters may block certain prompts
- Requires internet connection for API calls

## License

MIT License - Feel free to use and modify for your projects.

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the script format examples
3. Check Gemini API documentation
4. Open an issue on GitHub

---

**Built with:**
- [Google Gemini API](https://ai.google.dev/) - Imagen 3 for image generation
- [MoviePy](https://zulko.github.io/moviepy/) - Video composition
- [Click](https://click.palletsprojects.com/) - CLI interface
- [Rich](https://rich.readthedocs.io/) - Beautiful terminal output
