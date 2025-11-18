"""
Speech Recognition Module

Handles speech-to-text conversion using OpenAI Whisper
with proper error handling and chunking for large files.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
import json

logger = logging.getLogger(__name__)

class SpeechRecognizer:
    """Handles speech recognition using Whisper"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize speech recognizer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.model_name = config.get('whisper_model', 'base')
        self.language = config.get('language', 'auto')
        self.model = None
        
    def _load_model(self):
        """Load Whisper model lazily"""
        if self.model is None:
            try:
                import whisper
                
                logger.info(f"Loading Whisper model: {self.model_name}")
                self.model = whisper.load_model(self.model_name)
                logger.info("Whisper model loaded successfully")
                
            except Exception as e:
                logger.error(f"Error loading Whisper model: {e}")
                raise
    
    def transcribe(self, audio_path: str) -> List[Dict[str, Any]]:
        """
        Transcribe audio file to text with timestamps
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            List of transcript segments with timestamps
        """
        try:
            self._load_model()
            
            logger.info(f"Starting transcription: {audio_path}")
            
            # Load audio using librosa to avoid FFmpeg dependency issues
            import librosa
            import numpy as np
            
            # Load audio with librosa (Whisper uses 16kHz)
            audio_array, sr = librosa.load(audio_path, sr=16000)
            
            # Prepare transcription options
            options = {
                'language': None if self.language == 'auto' else self.language,
                'task': 'transcribe',
                'temperature': self.config.get('temperature', 0.0),
                'beam_size': self.config.get('beam_size', 5),
                'best_of': self.config.get('best_of', 5),
                'patience': self.config.get('patience', 1.0)
            }
            
            # Perform transcription with numpy array instead of file path
            result = self.model.transcribe(audio_array, **options)
            
            # Convert to our format
            segments = []
            for i, segment in enumerate(result['segments']):
                segments.append({
                    'id': i,
                    'start': segment['start'],
                    'end': segment['end'],
                    'text': segment['text'].strip(),
                    'confidence': segment.get('avg_logprob', 0.0),
                    'no_speech_prob': segment.get('no_speech_prob', 0.0)
                })
            
            logger.info(f"Transcription completed: {len(segments)} segments")
            
            # Save transcript for debugging
            self._save_transcript(segments, audio_path)
            
            return segments
            
        except Exception as e:
            logger.error(f"Error during transcription: {e}")
            raise
    
    def transcribe_chunked(self, audio_path: str, chunk_length: int = 300) -> List[Dict[str, Any]]:
        """
        Transcribe large audio file in chunks
        
        Args:
            audio_path: Path to audio file
            chunk_length: Length of each chunk in seconds
            
        Returns:
            List of transcript segments
        """
        try:
            import librosa
            import soundfile as sf
            import numpy as np
            
            logger.info(f"Starting chunked transcription: {audio_path}")
            
            # Load audio to get duration
            audio, sr = librosa.load(audio_path, sr=None)
            total_duration = len(audio) / sr
            
            if total_duration <= chunk_length:
                # File is small enough, use regular transcription
                return self.transcribe(audio_path)
            
            # Split into chunks
            chunk_size = int(chunk_length * sr)
            overlap = int(self.config.get('overlap_length', 5) * sr)
            
            all_segments = []
            chunk_start_time = 0
            
            for start_sample in range(0, len(audio), chunk_size - overlap):
                end_sample = min(start_sample + chunk_size, len(audio))
                chunk_audio = audio[start_sample:end_sample]
                
                # Skip very short chunks
                if len(chunk_audio) < sr * 2:  # Less than 2 seconds
                    continue
                
                # Save chunk to temporary file
                chunk_path = self.config['temp_dir'] / f"chunk_{start_sample}.wav"
                sf.write(str(chunk_path), chunk_audio, sr)
                
                try:
                    # Transcribe chunk
                    chunk_segments = self.transcribe(str(chunk_path))
                    
                    # Adjust timestamps
                    for segment in chunk_segments:
                        segment['start'] += chunk_start_time
                        segment['end'] += chunk_start_time
                        segment['id'] = len(all_segments)
                        all_segments.append(segment)
                    
                    chunk_start_time = start_sample / sr
                    
                finally:
                    # Clean up chunk file
                    if chunk_path.exists():
                        chunk_path.unlink()
            
            logger.info(f"Chunked transcription completed: {len(all_segments)} segments")
            return all_segments
            
        except Exception as e:
            logger.error(f"Error during chunked transcription: {e}")
            # Fall back to regular transcription
            return self.transcribe(audio_path)
    
    def detect_language(self, audio_path: str) -> Dict[str, Any]:
        """
        Detect the language of the audio
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with detected language and confidence
        """
        try:
            self._load_model()
            
            # Load audio for language detection
            import whisper
            
            # Use first 30 seconds for detection
            audio = whisper.load_audio(audio_path)
            audio = whisper.pad_or_trim(audio)
            
            # Make log-Mel spectrogram and move to same device as model
            mel = whisper.log_mel_spectrogram(audio).to(self.model.device)
            
            # Detect language
            _, probs = self.model.detect_language(mel)
            detected_lang = max(probs, key=probs.get)
            confidence = probs[detected_lang]
            
            logger.info(f"Detected language: {detected_lang} (confidence: {confidence:.3f})")
            
            return {
                'language': detected_lang,
                'confidence': confidence,
                'all_probabilities': probs
            }
            
        except Exception as e:
            logger.error(f"Error detecting language: {e}")
            return {
                'language': 'en',  # Default fallback
                'confidence': 0.0,
                'all_probabilities': {}
            }
    
    def _save_transcript(self, segments: List[Dict[str, Any]], audio_path: str) -> None:
        """
        Save transcript to file for debugging and backup
        
        Args:
            segments: List of transcript segments
            audio_path: Original audio path for naming
        """
        try:
            # Create transcript filename
            audio_name = Path(audio_path).stem
            transcript_path = self.config['cache_dir'] / f"transcript_{audio_name}.json"
            
            # Save transcript
            transcript_data = {
                'audio_path': audio_path,
                'model': self.model_name,
                'language': self.language,
                'segments': segments,
                'metadata': {
                    'total_segments': len(segments),
                    'total_duration': segments[-1]['end'] if segments else 0,
                    'total_words': sum(len(seg['text'].split()) for seg in segments)
                }
            }
            
            with open(transcript_path, 'w', encoding='utf-8') as f:
                json.dump(transcript_data, f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Transcript saved: {transcript_path}")
            
        except Exception as e:
            logger.warning(f"Could not save transcript: {e}")
    
    def load_cached_transcript(self, audio_path: str) -> Optional[List[Dict[str, Any]]]:
        """
        Load cached transcript if available
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Cached transcript segments or None
        """
        try:
            audio_name = Path(audio_path).stem
            transcript_path = self.config['cache_dir'] / f"transcript_{audio_name}.json"
            
            if not transcript_path.exists():
                return None
            
            with open(transcript_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Check if cache is still valid (same model, language)
            if (data.get('model') == self.model_name and 
                data.get('language') == self.language):
                logger.info(f"Using cached transcript: {transcript_path}")
                return data['segments']
            
            return None
            
        except Exception as e:
            logger.warning(f"Error loading cached transcript: {e}")
            return None
    
    def get_transcript_summary(self, segments: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary statistics for transcript
        
        Args:
            segments: List of transcript segments
            
        Returns:
            Dictionary with summary statistics
        """
        if not segments:
            return {}
        
        total_duration = segments[-1]['end'] - segments[0]['start']
        total_words = sum(len(seg['text'].split()) for seg in segments)
        avg_confidence = sum(seg.get('confidence', 0) for seg in segments) / len(segments)
        
        # Calculate speaking rate
        speaking_rate = total_words / (total_duration / 60) if total_duration > 0 else 0
        
        return {
            'total_segments': len(segments),
            'total_duration': total_duration,
            'total_words': total_words,
            'average_confidence': avg_confidence,
            'speaking_rate_wpm': speaking_rate,
            'avg_segment_length': total_duration / len(segments) if segments else 0
        }

# Test the module
if __name__ == "__main__":
    print("SpeechRecognizer module loaded successfully")