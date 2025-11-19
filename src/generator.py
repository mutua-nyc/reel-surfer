"""
Main reel generator script
"""
import os
import sys
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from config_loader import ReelConfig
from text_to_speech import TextToSpeech
from video_composer import VideoComposer


class ReelGenerator:
    """Generate Instagram reels from configuration files"""
    
    def __init__(self, project_root: Optional[str] = None):
        # Load environment variables
        load_dotenv()
        
        # Set up paths
        if project_root:
            self.project_root = Path(project_root)
        else:
            self.project_root = Path(__file__).parent.parent
        
        self.config_dir = self.project_root / 'config'
        self.output_dir = self.project_root / 'output'
        self.temp_dir = self.project_root / 'temp'
        
        # Create directories if they don't exist
        self.output_dir.mkdir(exist_ok=True)
        self.temp_dir.mkdir(exist_ok=True)
        
        # Initialize TTS
        elevenlabs_key = os.getenv('ELEVENLABS_API_KEY')
        self.tts = TextToSpeech(api_key=elevenlabs_key)
    
    def generate(self, config_path: str, verbose: bool = True) -> str:
        """
        Generate a reel from a configuration file
        
        Args:
            config_path: Path to YAML config file
            verbose: Print progress messages
            
        Returns:
            Path to generated video file
        """
        if verbose:
            print(f"\n{'='*60}")
            print(f"Generating Reel")
            print(f"{'='*60}\n")
        
        # Load configuration
        if verbose:
            print(f"Loading config: {config_path}")
        config = ReelConfig(config_path)
        
        if verbose:
            print(f"Title: {config.title}")
            print(f"Scenes: {len(config.scenes)}")
            print()
        
        # Generate audio for each scene
        audio_paths = []
        if config.audio['tts_enabled']:
            if verbose:
                print("Generating text-to-speech audio...")
            
            for i, scene in enumerate(config.scenes):
                text = scene.get('text', '')
                if text:
                    audio_filename = f"{config.output_filename.replace('.mp4', '')}_scene_{i}.mp3"
                    audio_path = self.temp_dir / audio_filename
                    
                    if verbose:
                        print(f"  Scene {i+1}: '{text[:50]}...'")
                    
                    self.tts.generate(
                        text=text,
                        output_path=str(audio_path),
                        speed=config.audio['speed']
                    )
                    audio_paths.append(str(audio_path))
                else:
                    audio_paths.append(None)
        else:
            audio_paths = [None] * len(config.scenes)
        
        if verbose:
            print()
        
        # Create video composer
        style = config.style
        composer = VideoComposer(
            width=style['width'],
            height=style['height'],
            fps=style['fps'],
            project_root=self.project_root
        )
        
        # Get background music path if specified
        bg_music = None
        if config.audio['background_music']:
            bg_music_path = self.project_root / 'assets' / 'audio' / config.audio['background_music']
            if bg_music_path.exists():
                bg_music = str(bg_music_path)
            elif verbose:
                print(f"Warning: Background music not found: {bg_music_path}")
        
        # Compose video
        output_path = self.output_dir / config.output_filename
        show_ui = style.get('show_ui', True)
        composer.compose_video(
            scenes=config.scenes,
            audio_paths=audio_paths,
            output_path=str(output_path),
            style=style,
            background_music=bg_music,
            background_volume=config.audio['background_volume'],
            show_ui=show_ui
        )
        
        # Clean up temp audio files
        if verbose:
            print("\nCleaning up temporary files...")
        for audio_path in audio_paths:
            if audio_path and Path(audio_path).exists():
                Path(audio_path).unlink()
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"✓ Reel generated successfully!")
            print(f"{'='*60}\n")
            print(f"Output: {output_path}")
            print()
        
        return str(output_path)
    
    def list_configs(self):
        """List all available configuration files"""
        configs = list(self.config_dir.glob('*.yaml')) + list(self.config_dir.glob('*.yml'))
        return sorted(configs)


def main():
    """CLI entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate Instagram reels from YAML configurations'
    )
    parser.add_argument(
        'config',
        nargs='?',
        help='Path to config YAML file'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available config files'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Suppress progress output'
    )
    
    args = parser.parse_args()
    
    generator = ReelGenerator()
    
    if args.list:
        print("\nAvailable configurations:")
        configs = generator.list_configs()
        if configs:
            for config in configs:
                print(f"  - {config.name}")
        else:
            print("  No configuration files found in config/")
        print()
        return
    
    if not args.config:
        parser.print_help()
        print("\nTip: Use --list to see available configurations")
        sys.exit(1)
    
    try:
        output = generator.generate(args.config, verbose=not args.quiet)
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        if not args.quiet:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

