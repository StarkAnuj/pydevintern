"""
Main Video Chapter Generator Class

This module provides the core functionality for generating chapters
from video files using speech recognition and content analysis.
"""

import os
import logging
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import json
from dataclasses import dataclass, asdict
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Chapter:
    """Represents a video chapter with metadata"""
    id: int
    title: str
    start_time: float  # seconds
    end_time: float    # seconds
    description: str = ""
    keywords: List[str] = None
    confidence: float = 0.0
    
    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []
    
    @property
    def duration(self) -> float:
        """Get chapter duration in seconds"""
        return self.end_time - self.start_time
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert chapter to dictionary"""
        return asdict(self)

@dataclass
class VideoInfo:
    """Represents video metadata"""
    filename: str
    duration: float  # seconds
    fps: float
    resolution: Tuple[int, int]
    language: str = "auto"
    file_size: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert video info to dictionary"""
        return asdict(self)

class VideoChapterGenerator:
    """
    Main class for generating video chapters using AI-powered analysis
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the chapter generator
        
        Args:
            config: Optional configuration dictionary
        """
        # Import here to avoid circular imports
        from config.settings import get_config
        
        self.config = get_config(config)
        self.video_info: Optional[VideoInfo] = None
        self.chapters: List[Chapter] = []
        
        logger.info("VideoChapterGenerator initialized")
        logger.info(f"Using Whisper model: {self.config['whisper_model']}")
        
    def generate_chapters(self, video_path: str, **kwargs) -> List[Chapter]:
        """
        Generate chapters for a video file
        
        Args:
            video_path: Path to the video file
            **kwargs: Additional parameters to override config
            
        Returns:
            List of generated chapters
        """
        try:
            logger.info(f"Starting chapter generation for: {video_path}")
            
            # Validate input file
            if not self._validate_video_file(video_path):
                raise ValueError(f"Invalid video file: {video_path}")
            
            # Update config with any provided kwargs
            runtime_config = self.config.copy()
            runtime_config.update(kwargs)
            
            # Step 1: Extract video information
            self.video_info = self._extract_video_info(video_path)
            logger.info(f"Video duration: {self.video_info.duration:.2f} seconds")
            
            # Step 2: Extract audio
            audio_path = self._extract_audio(video_path)
            logger.info(f"Audio extracted to: {audio_path}")
            
            # Step 3: Perform speech recognition
            transcript = self._transcribe_audio(audio_path, runtime_config)
            logger.info(f"Transcription completed: {len(transcript)} segments")
            
            # Step 4: Analyze content for chapter boundaries
            chapter_boundaries = self._analyze_content(transcript, runtime_config)
            logger.info(f"Found {len(chapter_boundaries)} chapter boundaries")
            
            # Step 5: Generate chapter titles and descriptions
            self.chapters = self._generate_chapter_metadata(
                chapter_boundaries, transcript, runtime_config
            )
            logger.info(f"Generated {len(self.chapters)} chapters")
            
            # Step 6: Optional scene detection
            if runtime_config.get('enable_scene_detection', False):
                self._enhance_with_scene_detection(video_path)
            
            # Step 7: Optimize chapter durations
            self._optimize_chapter_durations(runtime_config)
            
            logger.info("Chapter generation completed successfully")
            return self.chapters
            
        except Exception as e:
            logger.error(f"Error generating chapters: {e}")
            raise
        
        finally:
            # Cleanup temporary files
            self._cleanup_temp_files()
    
    def export_chapters(self, chapters: Optional[List[Chapter]] = None, 
                       format: str = "youtube", output_path: Optional[str] = None) -> str:
        """
        Export chapters in specified format
        
        Args:
            chapters: List of chapters to export (uses self.chapters if None)
            format: Export format (youtube, srt, vtt, csv, json)
            output_path: Output file path (auto-generated if None)
            
        Returns:
            Path to exported file
        """
        try:
            # Use provided chapters or default to instance chapters
            chapters_to_export = chapters or self.chapters
            
            if not chapters_to_export:
                raise ValueError("No chapters available to export")
            
            # Import formatter
            from .chapter_formatter import ChapterFormatter
            
            formatter = ChapterFormatter(self.config)
            
            # Generate output path if not provided
            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"chapters_{timestamp}"
                output_path = self.config['output_dir'] / f"{filename}.{format}"
            
            # Export chapters
            exported_path = formatter.export(chapters_to_export, format, output_path)
            logger.info(f"Chapters exported to: {exported_path}")
            
            return str(exported_path)
            
        except Exception as e:
            logger.error(f"Error exporting chapters: {e}")
            raise
    
    def _validate_video_file(self, video_path: str) -> bool:
        """
        Validate that the video file exists and is accessible
        
        Args:
            video_path: Path to video file
            
        Returns:
            True if valid, False otherwise
        """
        try:
            path = Path(video_path)
            
            if not path.exists():
                logger.error(f"Video file does not exist: {video_path}")
                return False
            
            if not path.is_file():
                logger.error(f"Path is not a file: {video_path}")
                return False
            
            # Check file extension
            supported_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv'}
            if path.suffix.lower() not in supported_extensions:
                logger.warning(f"Unsupported file extension: {path.suffix}")
                # Don't fail, as FFmpeg might still handle it
            
            # Check file size
            file_size = path.stat().st_size
            if file_size == 0:
                logger.error(f"Video file is empty: {video_path}")
                return False
            
            logger.info(f"Video file validated: {path.name} ({file_size / (1024*1024):.1f} MB)")
            return True
            
        except Exception as e:
            logger.error(f"Error validating video file: {e}")
            return False
    
    def _extract_video_info(self, video_path: str) -> VideoInfo:
        """
        Extract video metadata
        
        Args:
            video_path: Path to video file
            
        Returns:
            VideoInfo object with metadata
        """
        try:
            from .utils.video_utils import VideoProcessor
            
            processor = VideoProcessor()
            info = processor.get_video_info(video_path)
            
            return VideoInfo(
                filename=Path(video_path).name,
                duration=info['duration'],
                fps=info['fps'],
                resolution=(info['width'], info['height']),
                file_size=Path(video_path).stat().st_size
            )
            
        except Exception as e:
            logger.error(f"Error extracting video info: {e}")
            raise
    
    def _extract_audio(self, video_path: str) -> str:
        """
        Extract audio from video file
        
        Args:
            video_path: Path to video file
            
        Returns:
            Path to extracted audio file
        """
        try:
            from .audio_processor import AudioProcessor
            
            processor = AudioProcessor(self.config)
            audio_path = processor.extract_audio(video_path)
            
            return audio_path
            
        except Exception as e:
            logger.error(f"Error extracting audio: {e}")
            raise
    
    def _transcribe_audio(self, audio_path: str, config: Dict[str, Any]) -> List[Dict]:
        """
        Transcribe audio to text using Whisper
        
        Args:
            audio_path: Path to audio file
            config: Runtime configuration
            
        Returns:
            List of transcript segments with timestamps
        """
        try:
            from .speech_recognizer import SpeechRecognizer
            
            recognizer = SpeechRecognizer(config)
            transcript = recognizer.transcribe(audio_path)
            
            return transcript
            
        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            raise
    
    def _analyze_content(self, transcript: List[Dict], config: Dict[str, Any]) -> List[float]:
        """
        Analyze content for chapter boundaries
        
        Args:
            transcript: List of transcript segments
            config: Runtime configuration
            
        Returns:
            List of chapter boundary timestamps
        """
        try:
            from .content_analyzer import ContentAnalyzer
            
            analyzer = ContentAnalyzer(config)
            boundaries = analyzer.find_chapter_boundaries(transcript)
            
            return boundaries
            
        except Exception as e:
            logger.error(f"Error analyzing content: {e}")
            raise
    
    def _generate_chapter_metadata(self, boundaries: List[float], 
                                 transcript: List[Dict], 
                                 config: Dict[str, Any]) -> List[Chapter]:
        """
        Generate chapter titles and descriptions
        
        Args:
            boundaries: List of chapter boundary timestamps
            transcript: Original transcript segments
            config: Runtime configuration
            
        Returns:
            List of Chapter objects with metadata
        """
        try:
            from .content_analyzer import ContentAnalyzer
            
            analyzer = ContentAnalyzer(config)
            chapters = analyzer.generate_chapter_metadata(boundaries, transcript)
            
            return chapters
            
        except Exception as e:
            logger.error(f"Error generating chapter metadata: {e}")
            raise
    
    def _enhance_with_scene_detection(self, video_path: str) -> None:
        """
        Enhance chapters with visual scene detection (optional)
        
        Args:
            video_path: Path to video file
        """
        try:
            from .scene_detector import SceneDetector
            
            detector = SceneDetector(self.config)
            scene_changes = detector.detect_scenes(video_path)
            
            # Merge scene changes with existing chapters
            # This is a placeholder - implementation would merge the data
            logger.info(f"Scene detection found {len(scene_changes)} scene changes")
            
        except Exception as e:
            logger.warning(f"Scene detection failed: {e}")
    
    def _optimize_chapter_durations(self, config: Dict[str, Any]) -> None:
        """
        Optimize chapter durations based on configuration
        
        Args:
            config: Runtime configuration
        """
        try:
            min_duration = config['min_chapter_duration']
            max_duration = config['max_chapter_duration']
            
            # Merge short chapters
            merged_chapters = []
            current_chapter = None
            
            for chapter in self.chapters:
                if current_chapter is None:
                    current_chapter = chapter
                elif chapter.duration < min_duration:
                    # Merge with previous chapter
                    current_chapter.end_time = chapter.end_time
                    current_chapter.title = f"{current_chapter.title} & {chapter.title}"
                    current_chapter.description += f" {chapter.description}"
                    current_chapter.keywords.extend(chapter.keywords)
                else:
                    merged_chapters.append(current_chapter)
                    current_chapter = chapter
            
            if current_chapter:
                merged_chapters.append(current_chapter)
            
            # Split long chapters (simplified version)
            final_chapters = []
            for chapter in merged_chapters:
                if chapter.duration <= max_duration:
                    final_chapters.append(chapter)
                else:
                    # Simple split - in practice, you'd want more intelligent splitting
                    mid_point = chapter.start_time + (chapter.duration / 2)
                    
                    chapter1 = Chapter(
                        id=chapter.id,
                        title=f"{chapter.title} - Part 1",
                        start_time=chapter.start_time,
                        end_time=mid_point,
                        description=chapter.description,
                        keywords=chapter.keywords,
                        confidence=chapter.confidence
                    )
                    
                    chapter2 = Chapter(
                        id=len(final_chapters) + 1,
                        title=f"{chapter.title} - Part 2",
                        start_time=mid_point,
                        end_time=chapter.end_time,
                        description=chapter.description,
                        keywords=chapter.keywords,
                        confidence=chapter.confidence
                    )
                    
                    final_chapters.extend([chapter1, chapter2])
            
            self.chapters = final_chapters
            logger.info(f"Optimized to {len(self.chapters)} chapters")
            
        except Exception as e:
            logger.error(f"Error optimizing chapters: {e}")
    
    def _cleanup_temp_files(self) -> None:
        """Clean up temporary files created during processing"""
        try:
            temp_dir = Path(self.config['temp_dir'])
            
            # Clean up old temporary files (older than 1 hour)
            import time
            current_time = time.time()
            
            for file_path in temp_dir.glob('*'):
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > 3600:  # 1 hour
                        file_path.unlink()
                        logger.debug(f"Cleaned up temp file: {file_path}")
                        
        except Exception as e:
            logger.warning(f"Error during cleanup: {e}")
    
    def get_chapter_summary(self) -> Dict[str, Any]:
        """
        Get a summary of generated chapters
        
        Returns:
            Dictionary with chapter summary statistics
        """
        if not self.chapters:
            return {"error": "No chapters generated"}
        
        total_duration = sum(chapter.duration for chapter in self.chapters)
        avg_duration = total_duration / len(self.chapters)
        
        return {
            "total_chapters": len(self.chapters),
            "total_duration": total_duration,
            "average_duration": avg_duration,
            "shortest_chapter": min(self.chapters, key=lambda c: c.duration).duration,
            "longest_chapter": max(self.chapters, key=lambda c: c.duration).duration,
            "video_info": self.video_info.to_dict() if self.video_info else None
        }

# Example usage
if __name__ == "__main__":
    # This would be used for testing
    print("VideoChapterGenerator module loaded successfully")
    print("Use 'from src.chapter_generator import VideoChapterGenerator' to import")