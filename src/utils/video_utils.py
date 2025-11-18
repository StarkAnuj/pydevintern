"""
Video Processing Utilities

Helper functions for video file processing, metadata extraction,
and format handling.
"""

import logging
from typing import Dict, Any, Tuple, Optional, List
from pathlib import Path
import json

logger = logging.getLogger(__name__)

class VideoProcessor:
    """Handles video file processing and metadata extraction"""
    
    def __init__(self):
        """Initialize video processor"""
        self.supported_formats = {
            '.mp4', '.avi', '.mov', '.mkv', '.webm', 
            '.flv', '.wmv', '.m4v', '.3gp', '.ogv'
        }
    
    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """
        Extract comprehensive video metadata
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dictionary with video information
        """
        try:
            import moviepy
            
            logger.info(f"Extracting video info: {video_path}")
            
            # Load video
            video = moviepy.VideoFileClip(video_path)
            
            # Get basic properties
            info = {
                'filename': Path(video_path).name,
                'filepath': video_path,
                'duration': video.duration,
                'fps': video.fps,
                'width': video.w,
                'height': video.h,
                'resolution': f"{video.w}x{video.h}",
                'aspect_ratio': video.w / video.h if video.h > 0 else 0,
                'has_audio': video.audio is not None,
                'file_size': Path(video_path).stat().st_size,
                'format': Path(video_path).suffix.lower()
            }
            
            # Add audio information if available
            if video.audio:
                info['audio_info'] = {
                    'fps': video.audio.fps,
                    'duration': video.audio.duration,
                    'channels': getattr(video.audio, 'nchannels', 2)
                }
            
            # Close video to free memory
            video.close()
            
            logger.info(f"Video info extracted: {info['duration']:.1f}s, {info['resolution']}")
            return info
            
        except Exception as e:
            logger.error(f"Error extracting video info: {e}")
            raise
    
    def validate_video_file(self, video_path: str) -> bool:
        """
        Validate video file format and accessibility
        
        Args:
            video_path: Path to video file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            path = Path(video_path)
            
            # Check existence
            if not path.exists():
                logger.error(f"Video file not found: {video_path}")
                return False
            
            if not path.is_file():
                logger.error(f"Path is not a file: {video_path}")
                return False
            
            # Check format
            if path.suffix.lower() not in self.supported_formats:
                logger.warning(f"Potentially unsupported format: {path.suffix}")
                # Don't fail completely, as FFmpeg might handle it
            
            # Check file size
            file_size = path.stat().st_size
            if file_size == 0:
                logger.error(f"Video file is empty: {video_path}")
                return False
            
            # Try to open with MoviePy
            try:
                import moviepy
                video = moviepy.VideoFileClip(video_path)
                
                # Basic checks
                if video.duration <= 0:
                    logger.error(f"Video has invalid duration: {video.duration}")
                    video.close()
                    return False
                
                if video.fps <= 0:
                    logger.warning(f"Video has unusual FPS: {video.fps}")
                
                video.close()
                
            except Exception as e:
                logger.error(f"Cannot open video file: {e}")
                return False
            
            logger.info(f"Video file validated: {path.name}")
            return True
            
        except Exception as e:
            logger.error(f"Error validating video file: {e}")
            return False
    
    def get_video_format_info(self, video_path: str) -> Dict[str, Any]:
        """
        Get detailed format information using FFprobe
        
        Args:
            video_path: Path to video file
            
        Returns:
            Detailed format information
        """
        try:
            import ffmpeg
            
            # Use ffprobe to get detailed info
            probe = ffmpeg.probe(video_path)
            
            format_info = probe.get('format', {})
            streams = probe.get('streams', [])
            
            # Find video and audio streams
            video_stream = next((s for s in streams if s['codec_type'] == 'video'), None)
            audio_stream = next((s for s in streams if s['codec_type'] == 'audio'), None)
            
            info = {
                'container': format_info.get('format_name', ''),
                'duration': float(format_info.get('duration', 0)),
                'bit_rate': int(format_info.get('bit_rate', 0)),
                'size': int(format_info.get('size', 0))
            }
            
            if video_stream:
                info['video'] = {
                    'codec': video_stream.get('codec_name', ''),
                    'width': int(video_stream.get('width', 0)),
                    'height': int(video_stream.get('height', 0)),
                    'fps': eval(video_stream.get('r_frame_rate', '0/1')),
                    'bit_rate': int(video_stream.get('bit_rate', 0)),
                    'pixel_format': video_stream.get('pix_fmt', '')
                }
            
            if audio_stream:
                info['audio'] = {
                    'codec': audio_stream.get('codec_name', ''),
                    'sample_rate': int(audio_stream.get('sample_rate', 0)),
                    'channels': int(audio_stream.get('channels', 0)),
                    'bit_rate': int(audio_stream.get('bit_rate', 0))
                }
            
            return info
            
        except Exception as e:
            logger.warning(f"Could not get detailed format info: {e}")
            # Fall back to basic info
            return self.get_video_info(video_path)
    
    def estimate_processing_time(self, video_path: str, model_size: str = 'base') -> Dict[str, float]:
        """
        Estimate processing time for video
        
        Args:
            video_path: Path to video file
            model_size: Whisper model size
            
        Returns:
            Dictionary with time estimates
        """
        try:
            # Get video duration
            info = self.get_video_info(video_path)
            duration = info['duration']
            
            # Processing speed estimates (multipliers of real-time)
            speed_estimates = {
                'tiny': 10.0,    # 10x real-time
                'base': 5.0,     # 5x real-time
                'small': 3.0,    # 3x real-time
                'medium': 2.0,   # 2x real-time
                'large': 1.5     # 1.5x real-time
            }
            
            multiplier = speed_estimates.get(model_size, 3.0)
            
            # Estimate times
            transcription_time = duration / multiplier
            analysis_time = duration * 0.1  # ~10% of video duration
            total_time = transcription_time + analysis_time
            
            return {
                'video_duration': duration,
                'estimated_transcription': transcription_time,
                'estimated_analysis': analysis_time,
                'estimated_total': total_time,
                'processing_speed': f"{multiplier}x real-time"
            }
            
        except Exception as e:
            logger.error(f"Error estimating processing time: {e}")
            return {
                'video_duration': 0,
                'estimated_total': 0,
                'error': str(e)
            }
    
    def get_recommended_settings(self, video_path: str) -> Dict[str, Any]:
        """
        Get recommended processing settings based on video characteristics
        
        Args:
            video_path: Path to video file
            
        Returns:
            Recommended settings
        """
        try:
            info = self.get_video_info(video_path)
            duration = info['duration']
            file_size = info['file_size']
            
            recommendations = {}
            
            # Model size recommendation
            if duration < 300:  # < 5 minutes
                recommendations['whisper_model'] = 'base'
            elif duration < 1800:  # < 30 minutes
                recommendations['whisper_model'] = 'small'
            elif duration < 3600:  # < 1 hour
                recommendations['whisper_model'] = 'medium'
            else:
                recommendations['whisper_model'] = 'large'
            
            # Chapter settings
            target_chapters = max(3, min(20, int(duration / 180)))  # ~3 min per chapter
            recommendations['target_chapter_count'] = target_chapters
            recommendations['min_chapter_duration'] = max(30, duration / 20)
            recommendations['max_chapter_duration'] = min(600, duration / 3)
            
            # Processing settings
            if file_size > 500 * 1024 * 1024:  # > 500MB
                recommendations['use_chunked_processing'] = True
                recommendations['chunk_length'] = 300
            else:
                recommendations['use_chunked_processing'] = False
            
            # Memory usage
            if duration > 3600:  # > 1 hour
                recommendations['batch_size'] = 8
            else:
                recommendations['batch_size'] = 16
            
            logger.info(f"Generated recommendations for {duration:.1f}s video")
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return {}
    
    def extract_frame_at_time(self, video_path: str, timestamp: float, 
                            output_path: Optional[str] = None) -> str:
        """
        Extract a frame at specific timestamp for thumbnail
        
        Args:
            video_path: Path to video file
            timestamp: Time in seconds
            output_path: Output image path (optional)
            
        Returns:
            Path to extracted frame
        """
        try:
            import moviepy
            
            if output_path is None:
                video_name = Path(video_path).stem
                output_path = f"temp/frame_{video_name}_{int(timestamp)}.jpg"
            
            # Load video and extract frame
            video = moviepy.VideoFileClip(video_path)
            
            # Ensure timestamp is within video duration
            timestamp = min(timestamp, video.duration - 1)
            timestamp = max(0, timestamp)
            
            # Save frame
            frame = video.get_frame(timestamp)
            video.close()
            
            # Save using PIL
            from PIL import Image
            img = Image.fromarray(frame)
            img.save(output_path, 'JPEG', quality=85)
            
            logger.info(f"Frame extracted at {timestamp}s: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error extracting frame: {e}")
            raise
    
    def create_preview_video(self, video_path: str, segments: List[Tuple[float, float]], 
                           output_path: Optional[str] = None) -> str:
        """
        Create a preview video with chapter highlights
        
        Args:
            video_path: Path to original video
            segments: List of (start, end) tuples for preview segments
            output_path: Output video path (optional)
            
        Returns:
            Path to preview video
        """
        try:
            import moviepy
            
            if output_path is None:
                video_name = Path(video_path).stem
                output_path = f"output/preview_{video_name}.mp4"
            
            # Load original video
            video = moviepy.VideoFileClip(video_path)
            
            # Create clips for each segment
            clips = []
            for start, end in segments:
                # Limit segment length for preview
                segment_duration = min(end - start, 10)  # Max 10 seconds per segment
                segment_end = start + segment_duration
                
                clip = video.subclip(start, segment_end)
                clips.append(clip)
            
            # Concatenate clips
            if clips:
                preview = moviepy.concatenate_videoclips(clips)
                preview.write_videofile(output_path, codec='libx264', audio_codec='aac')
                preview.close()
            
            video.close()
            
            logger.info(f"Preview video created: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error creating preview video: {e}")
            raise

def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable format
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"

def format_timestamp(seconds: float, format_type: str = 'youtube') -> str:
    """
    Format timestamp for different export formats
    
    Args:
        seconds: Time in seconds
        format_type: Format type ('youtube', 'srt', 'vtt', etc.)
        
    Returns:
        Formatted timestamp string
    """
    if format_type == 'youtube':
        # YouTube format: M:SS or H:MM:SS
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}:{secs:02d}"
    
    elif format_type in ['srt', 'vtt']:
        # Subtitle format: HH:MM:SS,mmm or HH:MM:SS.mmm
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        separator = ',' if format_type == 'srt' else '.'
        return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millisecs:03d}"
    
    elif format_type == 'seconds':
        # Raw seconds
        return str(seconds)
    
    else:
        # Default HH:MM:SS
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

# Test the module
if __name__ == "__main__":
    print("VideoProcessor module loaded successfully")
    
    # Test formatting functions
    print(f"Format 125 seconds: {format_duration(125)}")
    print(f"YouTube timestamp: {format_timestamp(125, 'youtube')}")
    print(f"SRT timestamp: {format_timestamp(125, 'srt')}")