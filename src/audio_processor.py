"""
Audio Processing Module

Handles audio extraction from video files and preprocessing
for speech recognition.
"""

import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path
import tempfile
import uuid

logger = logging.getLogger(__name__)

class AudioProcessor:
    """Handles audio extraction and preprocessing"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize audio processor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.temp_dir = Path(config['temp_dir'])
        self.sample_rate = config.get('sample_rate', 16000)
        
    def extract_audio(self, video_path: str) -> str:
        """
        Extract audio from video file
        
        Args:
            video_path: Path to input video file
            
        Returns:
            Path to extracted audio file
        """
        try:
            import moviepy
            
            logger.info(f"Extracting audio from: {video_path}")
            
            # Generate unique temporary filename
            audio_filename = f"audio_{uuid.uuid4().hex[:8]}.wav"
            audio_path = self.temp_dir / audio_filename
            
            # Load video and extract audio
            video = moviepy.VideoFileClip(video_path)
            audio = video.audio
            
            # Ensure audio exists
            if audio is None:
                raise ValueError("Video file contains no audio track")
            
            # Write audio file with proper sample rate
            audio.write_audiofile(
                str(audio_path),
                fps=self.sample_rate,
                logger=None
            )
            
            # Clean up video objects
            audio.close()
            video.close()
            
            logger.info(f"Audio extracted successfully: {audio_path}")
            return str(audio_path)
            
        except Exception as e:
            logger.error(f"Error extracting audio: {e}")
            raise
    
    def preprocess_audio(self, audio_path: str) -> str:
        """
        Preprocess audio for optimal speech recognition
        
        Args:
            audio_path: Path to input audio file
            
        Returns:
            Path to preprocessed audio file
        """
        try:
            import librosa
            import soundfile as sf
            
            logger.info(f"Preprocessing audio: {audio_path}")
            
            # Load audio
            audio, sr = librosa.load(audio_path, sr=self.sample_rate)
            
            # Apply noise reduction (simple version)
            audio = self._reduce_noise(audio)
            
            # Normalize audio
            audio = librosa.util.normalize(audio)
            
            # Generate output path
            processed_filename = f"processed_{uuid.uuid4().hex[:8]}.wav"
            processed_path = self.temp_dir / processed_filename
            
            # Save preprocessed audio
            sf.write(str(processed_path), audio, self.sample_rate)
            
            logger.info(f"Audio preprocessed: {processed_path}")
            return str(processed_path)
            
        except Exception as e:
            logger.error(f"Error preprocessing audio: {e}")
            # Return original path if preprocessing fails
            return audio_path
    
    def _reduce_noise(self, audio):
        """
        Simple noise reduction using spectral gating
        
        Args:
            audio: Audio signal array
            
        Returns:
            Denoised audio array
        """
        try:
            import numpy as np
            import librosa
            
            # Compute spectral centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=self.sample_rate)[0]
            
            # Simple gate based on spectral centroid
            threshold = np.percentile(spectral_centroids, 20)
            
            # Apply gating (simplified)
            frames = librosa.frames_to_time(range(len(spectral_centroids)), sr=self.sample_rate)
            
            for i, centroid in enumerate(spectral_centroids):
                if centroid < threshold:
                    start_sample = int(frames[i] * self.sample_rate)
                    end_sample = int((frames[i] + 0.1) * self.sample_rate)  # 100ms frame
                    end_sample = min(end_sample, len(audio))
                    
                    # Reduce volume for noisy frames
                    audio[start_sample:end_sample] *= 0.5
            
            return audio
            
        except Exception:
            # Return original if noise reduction fails
            return audio
    
    def get_audio_info(self, audio_path: str) -> Dict[str, Any]:
        """
        Get audio file information
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with audio information
        """
        try:
            import librosa
            
            # Load audio to get info
            audio, sr = librosa.load(audio_path, sr=None)
            duration = librosa.get_duration(y=audio, sr=sr)
            
            return {
                'duration': duration,
                'sample_rate': sr,
                'channels': 1 if len(audio.shape) == 1 else audio.shape[0],
                'samples': len(audio)
            }
            
        except Exception as e:
            logger.error(f"Error getting audio info: {e}")
            return {}

# Test the module
if __name__ == "__main__":
    print("AudioProcessor module loaded successfully")