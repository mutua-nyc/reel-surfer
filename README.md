# Reel Generator for mutua.nyc

An automated Python-based system for generating video essay Instagram reels to promote [mutua.nyc](https://www.mutua.nyc/) - infrastructure for community care and mutual aid networks.

## Overview

This tool generates Instagram-ready vertical video reels (9:16 aspect ratio) from simple YAML configuration files. You control the narrative, pacing, and visual style, while the system handles:

- Text-to-speech voiceover generation
- Animated text overlays
- Scene composition and transitions
- Audio mixing
- Video rendering optimized for Instagram

## Features

- 🎬 **Automated video generation** from declarative YAML configs
- 🗣️ **Text-to-speech** with multiple backend support (ElevenLabs, macOS `say`, espeak)
- 🎨 **Customizable visual styles** (fonts, colors, backgrounds, positioning)
- 🎵 **Background music** support with volume control
- ⚡ **Fast iteration** - edit config, regenerate video
- 📱 **Instagram-optimized** output (1080x1920, proper codecs)

## Installation

### Prerequisites

- Python 3.8+
- ffmpeg (for audio/video processing)
- ImageMagick (for text rendering)

#### Install ffmpeg and ImageMagick

**macOS:**
```bash
brew install ffmpeg imagemagick
```

**Linux:**
```bash
sudo apt-get install ffmpeg imagemagick
```

**Windows:**
- Download ffmpeg from https://ffmpeg.org/download.html
- Download ImageMagick from https://imagemagick.org/script/download.php

### Setup

1. Clone or navigate to this repository:
```bash
cd reel-surver-v2
```

2. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. (Optional) Configure API keys for enhanced TTS:
```bash
cp .env.example .env
# Edit .env and add your ELEVENLABS_API_KEY
```

### ImageMagick Configuration (Important!)

MoviePy requires ImageMagick for text rendering. If you get errors about ImageMagick, you may need to configure its path:

1. Find ImageMagick's `convert` binary:
```bash
which convert  # macOS/Linux
```

2. Edit the MoviePy config:
```python
# In Python, run once:
import moviepy.config as conf
conf.change_settings({"IMAGEMAGICK_BINARY": "/path/to/convert"})
```

Or set it via environment variable:
```bash
export IMAGEMAGICK_BINARY="/usr/local/bin/convert"
```

## Quick Start

Generate a video from an example config:

```bash
python src/generator.py config/example_fireaid.yaml
```

This will:
1. Load the configuration
2. Generate text-to-speech audio for each scene
3. Compose the video with text overlays
4. Output to `output/fireaid_infrastructure_for_community_care.mp4`

## Usage

### List available configs:
```bash
python src/generator.py --list
```

### Generate a specific reel:
```bash
python src/generator.py config/your_config.yaml
```

### Quiet mode (less output):
```bash
python src/generator.py config/your_config.yaml --quiet
```

## Creating Your Own Reels

### Basic YAML Structure

Create a new file in `config/my_reel.yaml`:

```yaml
title: "Your Reel Title"
description: "Optional description"

# Audio settings
audio:
  tts_enabled: true
  voice: default
  speed: 1.0
  background_music: null  # or "music.mp3" in assets/audio/
  background_volume: 0.3

# Visual style (global defaults)
style:
  width: 1080
  height: 1920
  fps: 30
  background_color: "#000000"
  text_color: "#ffffff"
  font_size: 70
  font_family: "Arial-Bold"
  text_position: "center"

# Scenes (the actual content)
scenes:
  - text: "Your first scene text"
    duration: 4.0
    background: "#0a0a0a"
    
  - text: "Second scene with different styling"
    duration: 5.0
    background: "#1a0f0a"
    font_size: 65
    text_color: "#4ade80"
```

### Scene Options

Each scene supports:

- `text` (string): The text to display and speak
- `duration` (float): Duration in seconds (optional if using TTS - will auto-adjust)
- `background_type` (string): `"color"` or `"image"`
- `background` (string): Hex color or path to image file
- `font_size` (int): Override global font size
- `text_color` (string): Override global text color
- `font_family` (string): Font name (must be installed on system)
- `text_position` (string): `"center"`, `"top"`, `"bottom"`, or custom
- `transition` (string): `"fade"` or `null`
- `transition_duration` (float): Transition duration in seconds

### Advanced: Background Images

To use images as backgrounds:

1. Place images in `assets/images/`
2. Reference in scene config:

```yaml
scenes:
  - text: "Scene with image background"
    duration: 5.0
    background_type: "image"
    background: "assets/images/your_image.jpg"
```

### Advanced: Background Music

1. Place audio file in `assets/audio/`
2. Reference in config:

```yaml
audio:
  background_music: "your_music.mp3"
  background_volume: 0.2  # 0.0 to 1.0
```

## Text-to-Speech Options

The system supports multiple TTS backends:

### 1. System TTS (Default, Free)
- **macOS**: Uses built-in `say` command
- **Linux**: Uses `espeak` (install: `sudo apt-get install espeak`)
- **Voices**: Run `say -v ?` (macOS) or `espeak --voices` (Linux) to list

### 2. ElevenLabs (High Quality, Paid)
- Sign up at https://elevenlabs.io/
- Add API key to `.env`: `ELEVENLABS_API_KEY=your_key`
- Set voice ID in config: `audio.voice: "your_voice_id"`

## Project Structure

```
reel-surver-v2/
├── src/
│   ├── generator.py         # Main entry point
│   ├── config_loader.py     # YAML config parser
│   ├── text_to_speech.py    # TTS engine
│   └── video_composer.py    # Video generation
├── config/
│   ├── example_fireaid.yaml
│   ├── example_mutual_aid.yaml
│   └── example_data_sovereignty.yaml
├── assets/
│   ├── images/              # Background images
│   ├── audio/               # Background music
│   └── fonts/               # Custom fonts
├── output/                  # Generated videos
├── temp/                    # Temporary audio files
├── requirements.txt
└── README.md
```

## Example Configs

Three example configs are included:

1. **example_fireaid.yaml** - Case study narrative about FireAid's impact
2. **example_mutual_aid.yaml** - Concept explainer on mutual aid infrastructure
3. **example_data_sovereignty.yaml** - Short explainer on data sovereignty

Try generating these to see different styles:
```bash
python src/generator.py config/example_fireaid.yaml
python src/generator.py config/example_mutual_aid.yaml
python src/generator.py config/example_data_sovereignty.yaml
```

## Tips & Best Practices

### Pacing
- Keep scenes between 3-6 seconds for good pacing
- Total reel length: 30-60 seconds works well for Instagram

### Text
- Keep text short and punchy (under 15 words per scene)
- Use sentence fragments for impact
- End with a call-to-action or brand mention

### Visuals
- Use subtle color variations between scenes for visual interest
- Dark backgrounds (#0a0a0a to #2a2a2a) work well for text contrast
- Increase font size for emphasis on key phrases

### Audio
- Adjust TTS speed (0.9-1.1) for natural pacing
- Keep background music volume low (0.2-0.3) so it doesn't compete with voiceover
- Test on phone speakers - Instagram audio is often played quietly

## Troubleshooting

### "ImageMagick not found"
- Install ImageMagick and configure path (see Installation section)

### "No module named 'moviepy'"
- Make sure virtual environment is activated: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### TTS audio sounds robotic
- Try adjusting speed: `audio.speed: 1.05`
- Consider using ElevenLabs API for higher quality
- On macOS, try different voices: `say -v ?` to list

### Video takes a long time to render
- This is normal for first render (moviepy compiles)
- Subsequent renders are faster
- Reduce fps to 24 if needed
- Use `--quiet` flag to reduce output

### Text doesn't fit on screen
- Reduce font_size in scene config
- Shorten text
- MoviePy auto-wraps text to 90% of screen width

## Development

### Adding New Features

The codebase follows a modular design:

- **config_loader.py**: Add new config options
- **text_to_speech.py**: Add new TTS backends
- **video_composer.py**: Add new visual effects
- **generator.py**: Orchestrate the pipeline

### Testing Changes

Iterate quickly by:
1. Edit YAML config
2. Run generator
3. Preview video
4. Repeat

No need to touch Python code for most changes!

## License

This project is built for mutua.nyc, a fiscally sponsored project of The Hack Foundation (EIN: 81-2908499).

## Contributing

This tool is designed to support mutual aid networks and community care infrastructure. If you have ideas for improvements or find bugs, please reach out.

---

**Built with ❤️ for community care**

[mutua.nyc](https://www.mutua.nyc/) | [GitHub](https://github.com/mutua-nyc)

