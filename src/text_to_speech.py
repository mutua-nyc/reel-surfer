"""
Text-to-speech module with multiple backend support
"""
import os
from pathlib import Path
from typing import Optional
import subprocess
import sys


class TextToSpeech:
    """Handle text-to-speech conversion with fallback options"""
    
    def __init__(self, api_key: Optional[str] = None, voice: str = 'default'):
        self.api_key = api_key
        self.voice = voice
        self.backend = self._determine_backend()
    
    def _determine_backend(self) -> str:
        """Determine which TTS backend to use"""
        if self.api_key:
            try:
                import elevenlabs
                return 'elevenlabs'
            except ImportError:
                print("ElevenLabs not installed, falling back to system TTS")
        
        # Check for system TTS
        if sys.platform == 'darwin':  # macOS
            return 'macos'
        elif sys.platform == 'linux':
            return 'espeak'
        elif sys.platform == 'win32':
            return 'sapi'
        
        raise RuntimeError("No TTS backend available")
    
    def generate(self, text: str, output_path: str, speed: float = 1.0) -> str:
        """
        Generate speech from text
        
        Args:
            text: Text to convert to speech
            output_path: Where to save the audio file
            speed: Speech speed multiplier
            
        Returns:
            Path to generated audio file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if self.backend == 'elevenlabs':
            return self._generate_elevenlabs(text, str(output_path))
        elif self.backend == 'macos':
            return self._generate_macos(text, str(output_path), speed)
        elif self.backend == 'espeak':
            return self._generate_espeak(text, str(output_path), speed)
        else:
            raise RuntimeError(f"Backend {self.backend} not implemented")
    
    def _generate_elevenlabs(self, text: str, output_path: str) -> str:
        """Generate using ElevenLabs API"""
        from elevenlabs import generate, save, voices
        
        # Use first available voice if 'default'
        voice_id = self.voice
        if voice_id == 'default':
            voice_list = voices()
            voice_id = voice_list[0].voice_id if voice_list else 'ErXwobaYiN019PkySvjV'
        
        audio = generate(
            text=text,
            voice=voice_id,
            model="eleven_monolingual_v1"
        )
        
        save(audio, output_path)
        return output_path
    
    def _generate_macos(self, text: str, output_path: str, speed: float = 1.0) -> str:
        """Generate using macOS 'say' command"""
        # First generate AIFF, then convert to mp3
        aiff_path = output_path.replace('.mp3', '.aiff')
        
        # Calculate rate (macOS 'say' uses words per minute, default ~200)
        rate = int(200 * speed)
        
        # Generate speech
        cmd = ['say', '-o', aiff_path, '-r', str(rate)]
        if self.voice != 'default':
            cmd.extend(['-v', self.voice])
        cmd.append(text)
        
        subprocess.run(cmd, check=True)
        
        # Convert to mp3 using ffmpeg
        subprocess.run([
            'ffmpeg', '-i', aiff_path, '-acodec', 'libmp3lame',
            '-y', output_path
        ], check=True, capture_output=True)
        
        # Clean up AIFF
        Path(aiff_path).unlink()
        
        return output_path
    
    def _generate_espeak(self, text: str, output_path: str, speed: float = 1.0) -> str:
        """Generate using espeak (Linux)"""
        wav_path = output_path.replace('.mp3', '.wav')
        
        # Calculate speed (espeak uses words per minute)
        wpm = int(175 * speed)
        
        # Generate speech
        subprocess.run([
            'espeak', '-w', wav_path, '-s', str(wpm), text
        ], check=True)
        
        # Convert to mp3
        subprocess.run([
            'ffmpeg', '-i', wav_path, '-acodec', 'libmp3lame',
            '-y', output_path
        ], check=True, capture_output=True)
        
        # Clean up WAV
        Path(wav_path).unlink()
        
        return output_path

