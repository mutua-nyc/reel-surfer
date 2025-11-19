# Quick Start Guide

Get your first reel generated in under 5 minutes!

## 1. Install Dependencies

```bash
# Install system dependencies (macOS)
brew install ffmpeg imagemagick

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt
```

## 2. Generate Your First Reel

```bash
# Generate the FireAid example
./generate.py config/example_fireaid.yaml
```

Or using Python directly:
```bash
python src/generator.py config/example_fireaid.yaml
```

**Output**: `output/fireaid_infrastructure_for_community_care.mp4`

## 3. Preview the Video

Open the generated video and check it out!

```bash
open output/fireaid_infrastructure_for_community_care.mp4
```

## 4. Create Your Own

Copy an example config:
```bash
cp config/example_fireaid.yaml config/my_reel.yaml
```

Edit `config/my_reel.yaml`:
- Change the `title`
- Modify the `scenes` text
- Adjust colors and timing

Generate your custom reel:
```bash
./generate.py config/my_reel.yaml
```

## Tips for Iteration

1. **Start simple**: Use one of the examples as a template
2. **Edit the YAML**: Tweak text, colors, and timing
3. **Regenerate**: Run the command again
4. **Preview**: Check the output
5. **Repeat**: Keep refining until perfect!

## Customization Quick Reference

### Change text content:
```yaml
scenes:
  - text: "Your new message here"
```

### Change colors:
```yaml
background: "#1a0f0a"  # Dark red-brown
text_color: "#4ade80"  # Green
```

### Change timing:
```yaml
duration: 5.0  # 5 seconds
```

### Change text size:
```yaml
font_size: 80  # Larger text
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore all three example configs for different styles
- Add your own images to `assets/images/`
- Add background music to `assets/audio/`

## Need Help?

### Common Issues

**"ImageMagick not found"**
```bash
# macOS
brew install imagemagick

# Set path if needed
export IMAGEMAGICK_BINARY="/usr/local/bin/convert"
```

**"Virtual environment not activated"**
```bash
source venv/bin/activate
```

**"Module not found"**
```bash
pip install -r requirements.txt
```

---

Happy reel making! 🎬✨

