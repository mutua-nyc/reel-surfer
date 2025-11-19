"""
Video composition using moviepy
"""
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    VideoClip, ImageClip, CompositeVideoClip, AudioFileClip,
    concatenate_videoclips, TextClip, ColorClip
)
from moviepy.video.fx.all import fadein, fadeout


class VideoComposer:
    """Compose video from scenes and audio"""
    
    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 30, project_root: Optional[Path] = None):
        self.width = width
        self.height = height
        self.fps = fps
        
        # Set up font directory
        if project_root:
            self.font_dir = Path(project_root) / 'assets' / 'fonts'
        else:
            self.font_dir = Path(__file__).parent.parent / 'assets' / 'fonts'
    
    def _resolve_font(self, font_family: str) -> str:
        """
        Resolve font family name to font file path
        
        Args:
            font_family: Font family name (e.g. 'Inter-Bold', 'Arial')
            
        Returns:
            Font file path or font family name if not found in assets
        """
        # Check if it's a custom font in our assets
        font_path = self.font_dir / f"{font_family}.ttf"
        if font_path.exists():
            return str(font_path)
        
        # Fall back to system font
        return font_family
    
    def create_text_clip(
        self,
        text: str,
        duration: float,
        font_size: int = 60,
        color: str = 'white',
        font_family: str = 'Arial',
        position: str = 'center',
        bg_color: Optional[str] = None
    ) -> VideoClip:
        """
        Create a text clip with optional background
        
        Args:
            text: Text to display
            duration: Duration in seconds
            font_size: Font size
            color: Text color
            font_family: Font family name
            position: Text position ('center', 'top', 'bottom')
            bg_color: Background color (optional)
        """
        # Resolve font path
        font = self._resolve_font(font_family)
        
        # Create text clip
        txt_clip = TextClip(
            text,
            fontsize=font_size,
            color=color,
            font=font,
            size=(self.width * 0.9, None),  # 90% width for padding
            method='caption',
            align='center'
        ).set_duration(duration)
        
        # Position the text
        if position == 'center':
            txt_clip = txt_clip.set_position('center')
        elif position == 'top':
            txt_clip = txt_clip.set_position(('center', 100))
        elif position == 'bottom':
            txt_clip = txt_clip.set_position(('center', self.height - txt_clip.h - 100))
        else:
            txt_clip = txt_clip.set_position(position)
        
        # Create background if specified
        if bg_color:
            bg = ColorClip(
                size=(self.width, self.height),
                color=self._hex_to_rgb(bg_color)
            ).set_duration(duration)
            return CompositeVideoClip([bg, txt_clip])
        
        return txt_clip
    
    def create_image_clip(
        self,
        image_path: str,
        duration: float,
        position: str = 'center',
        scale: float = 1.0
    ) -> VideoClip:
        """Create a clip from an image"""
        clip = ImageClip(image_path).set_duration(duration)
        
        # Scale if needed
        if scale != 1.0:
            clip = clip.resize(scale)
        
        clip = clip.set_position(position)
        return clip
    
    def create_color_clip(
        self,
        color: str,
        duration: float
    ) -> VideoClip:
        """Create a solid color background clip"""
        rgb = self._hex_to_rgb(color)
        return ColorClip(
            size=(self.width, self.height),
            color=rgb
        ).set_duration(duration)
    
    def create_ui_overlay(
        self,
        duration: float,
        start_frame: int,
        fps: int,
        style: Dict[str, Any] = None
    ) -> VideoClip:
        """
        Create UI overlay with header and footer bars
        
        Args:
            duration: Duration in seconds
            start_frame: Starting frame number
            fps: Frames per second
            style: Global style settings
        """
        style = style or {}
        
        # Get colors (inverted from main style for contrast)
        bg_color = style.get('background_color', '#ffffff')
        text_color = style.get('text_color', '#000000')
        
        # Bar settings
        bar_height = 120
        ui_color_hex = style.get('text_color', '#000000')
        font = self._resolve_font('Inter-Bold')
        font_size_small = 32
        
        def get_overlay_image(t):
            """Generate PIL Image for UI overlay at time t"""
            current_frame = start_frame + int(t * fps)
            ui_rgb = self._hex_to_rgb(ui_color_hex)
            
            # Create transparent image
            img = Image.new('RGBA', (self.width, self.height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Draw top line
            draw.line([(0, bar_height), (self.width, bar_height)], fill=ui_rgb, width=2)
            
            # Draw bottom line
            draw.line([(0, self.height - bar_height), (self.width, self.height - bar_height)], fill=ui_rgb, width=2)
            
            # Load fonts
            try:
                font_small = ImageFont.truetype(font, font_size_small)
            except:
                font_small = ImageFont.load_default()
            
            # Header text
            header_y = (bar_height - font_size_small) // 2 + 5
            draw.text((20, header_y), "mutua.nyc", fill=ui_rgb, font=font_small)
            
            frame_text = f"{current_frame:04d}"
            frame_bbox = draw.textbbox((0, 0), frame_text, font=font_small)
            frame_width = frame_bbox[2] - frame_bbox[0]
            draw.text((self.width - frame_width - 20, header_y), frame_text, fill=ui_rgb, font=font_small)
            
            # Footer text
            footer_text = "infrastructure for community care"
            footer_bbox = draw.textbbox((0, 0), footer_text, font=font_small)
            footer_width = footer_bbox[2] - footer_bbox[0]
            footer_x = (self.width - footer_width) // 2
            footer_y = self.height - bar_height + (bar_height - font_size_small) // 2 + 5
            draw.text((footer_x, footer_y), footer_text, fill=ui_rgb, font=font_small)
            
            return img

        def make_frame(t):
            """Generate RGB frame"""
            img = get_overlay_image(t)
            # Convert to RGB (ignoring alpha for the color channel)
            # We must return RGB for moviepy compatibility with other RGB clips
            return np.array(img.convert('RGB'))
            
        def make_mask(t):
            """Generate Alpha mask"""
            img = get_overlay_image(t)
            # Return alpha channel normalized to 0-1
            return np.array(img.split()[-1]).astype(float) / 255.0
        
        clip = VideoClip(make_frame, duration=duration)
        mask = VideoClip(make_mask, duration=duration, ismask=True)
        clip = clip.set_mask(mask)
        
        return clip
    
    def create_scene(
        self,
        scene_config: Dict[str, Any],
        audio_path: Optional[str] = None,
        style: Dict[str, Any] = None,
        start_frame: int = 0,
        show_ui: bool = True
    ) -> VideoClip:
        """
        Create a video clip from a scene configuration
        
        Args:
            scene_config: Scene configuration dict
            audio_path: Optional path to audio file
            style: Global style settings
            start_frame: Starting frame number for this scene
            show_ui: Whether to show UI overlay
        """
        style = style or {}
        
        # Get scene properties
        text = scene_config.get('text', '')
        duration = scene_config.get('duration', 3.0)
        bg_type = scene_config.get('background_type', 'color')
        bg_value = scene_config.get('background', style.get('background_color', '#000000'))
        
        # Get text style
        font_size = scene_config.get('font_size', style.get('font_size', 60))
        text_color = scene_config.get('text_color', style.get('text_color', 'white'))
        font_family = scene_config.get('font_family', style.get('font_family', 'Arial'))
        text_position = scene_config.get('text_position', style.get('text_position', 'center'))
        
        # Create background
        if bg_type == 'color':
            background = self.create_color_clip(bg_value, duration)
        elif bg_type == 'image':
            background = self.create_image_clip(bg_value, duration, position='center')
            # Resize to fill
            background = background.resize((self.width, self.height))
        else:
            background = self.create_color_clip('#000000', duration)
        
        # Create text overlay if text exists
        clips = [background]
        if text:
            text_clip = self.create_text_clip(
                text,
                duration,
                font_size=font_size,
                color=text_color,
                font_family=font_family,
                position=text_position
            )
            clips.append(text_clip)
        
        # Add UI overlay if enabled
        if show_ui:
            ui_overlay = self.create_ui_overlay(duration, start_frame, self.fps, style)
            clips.append(ui_overlay)
        
        # Composite the clips
        scene_clip = CompositeVideoClip(clips, size=(self.width, self.height))
        
        # Add audio if provided
        if audio_path and Path(audio_path).exists():
            audio = AudioFileClip(audio_path)
            # Trim or loop audio to match duration
            if audio.duration > duration:
                audio = audio.subclip(0, duration)
            elif audio.duration < duration:
                # If audio is shorter, adjust scene duration to match
                scene_clip = scene_clip.set_duration(audio.duration)
            scene_clip = scene_clip.set_audio(audio)
        
        # Add transitions if specified
        transition = scene_config.get('transition', None)
        if transition == 'fade':
            fade_duration = scene_config.get('transition_duration', 0.5)
            scene_clip = fadein(scene_clip, fade_duration)
            scene_clip = fadeout(scene_clip, fade_duration)
        
        return scene_clip
    
    def compose_video(
        self,
        scenes: List[Dict[str, Any]],
        audio_paths: List[Optional[str]],
        output_path: str,
        style: Dict[str, Any] = None,
        background_music: Optional[str] = None,
        background_volume: float = 0.3,
        show_ui: bool = True
    ) -> str:
        """
        Compose final video from scenes
        
        Args:
            scenes: List of scene configurations
            audio_paths: List of audio file paths (one per scene)
            output_path: Output video file path
            style: Global style settings
            background_music: Optional background music path
            background_volume: Background music volume (0.0 to 1.0)
            show_ui: Whether to show UI overlay
            
        Returns:
            Path to output video
        """
        print(f"Composing video with {len(scenes)} scenes...")
        
        # Create clips for each scene, tracking frame numbers
        scene_clips = []
        current_frame = 0
        for i, (scene, audio_path) in enumerate(zip(scenes, audio_paths)):
            print(f"  Creating scene {i+1}/{len(scenes)}...")
            clip = self.create_scene(scene, audio_path, style, start_frame=current_frame, show_ui=show_ui)
            scene_clips.append(clip)
            # Update frame counter
            current_frame += int(clip.duration * self.fps)
        
        # Concatenate all scenes
        print("Concatenating scenes...")
        final_clip = concatenate_videoclips(scene_clips, method='compose')
        
        # Add background music if provided
        if background_music and Path(background_music).exists():
            print("Adding background music...")
            bg_audio = AudioFileClip(background_music)
            
            # Loop or trim to match video duration
            if bg_audio.duration < final_clip.duration:
                # Loop the music
                loops = int(final_clip.duration / bg_audio.duration) + 1
                bg_audio = concatenate_audioclips([bg_audio] * loops)
            bg_audio = bg_audio.subclip(0, final_clip.duration)
            
            # Adjust volume
            bg_audio = bg_audio.volumex(background_volume)
            
            # Mix with existing audio
            if final_clip.audio:
                from moviepy.audio.AudioClip import CompositeAudioClip
                final_audio = CompositeAudioClip([final_clip.audio, bg_audio])
                final_clip = final_clip.set_audio(final_audio)
            else:
                final_clip = final_clip.set_audio(bg_audio)
        
        # Write video file
        print(f"Writing video to {output_path}...")
        final_clip.write_videofile(
            output_path,
            fps=self.fps,
            codec='libx264',
            audio_codec='aac',
            preset='medium',
            threads=4
        )
        
        # Clean up
        final_clip.close()
        for clip in scene_clips:
            clip.close()
        
        print(f"✓ Video created: {output_path}")
        return output_path
    
    @staticmethod
    def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

