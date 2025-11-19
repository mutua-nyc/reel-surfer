"""
Configuration loader for reel generation
"""
import yaml
from pathlib import Path
from typing import Dict, Any, List


class ReelConfig:
    """Configuration for a single reel"""
    
    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self.data = self._load_config()
        self._validate()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load YAML configuration file"""
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _validate(self):
        """Validate required fields"""
        required = ['title', 'scenes']
        for field in required:
            if field not in self.data:
                raise ValueError(f"Missing required field: {field}")
        
        if not self.data['scenes']:
            raise ValueError("At least one scene is required")
    
    @property
    def title(self) -> str:
        return self.data['title']
    
    @property
    def description(self) -> str:
        return self.data.get('description', '')
    
    @property
    def scenes(self) -> List[Dict[str, Any]]:
        return self.data['scenes']
    
    @property
    def style(self) -> Dict[str, Any]:
        """Visual style settings"""
        defaults = {
            'width': 1080,
            'height': 1920,  # 9:16 aspect ratio
            'fps': 30,
            'background_color': '#000000',
            'text_color': '#FFFFFF',
            'font_size': 60,
            'font_family': 'Inter-SemiBold',
            'text_position': 'center',
            'transition_duration': 0.5
        }
        return {**defaults, **self.data.get('style', {})}
    
    @property
    def audio(self) -> Dict[str, Any]:
        """Audio settings"""
        defaults = {
            'tts_enabled': True,
            'voice': 'default',
            'speed': 1.0,
            'background_music': None,
            'background_volume': 0.3
        }
        return {**defaults, **self.data.get('audio', {})}
    
    @property
    def output_filename(self) -> str:
        """Generate output filename from title"""
        safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '' 
                            for c in self.title)
        return f"{safe_title.replace(' ', '_').lower()}.mp4"

