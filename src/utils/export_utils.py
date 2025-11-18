"""
Export Utilities

Helper functions for formatting and exporting chapters in various formats.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
import json
import csv
from datetime import datetime

logger = logging.getLogger(__name__)

class ChapterExporter:
    """Helper class for exporting chapters in different formats"""
    
    def __init__(self):
        """Initialize chapter exporter"""
        self.supported_formats = ['youtube', 'srt', 'vtt', 'csv', 'json', 'txt']
    
    def export_to_format(self, chapters: List['Chapter'], format_type: str, 
                        output_path: str) -> bool:
        """
        Export chapters to specified format
        
        Args:
            chapters: List of chapter objects
            format_type: Target format
            output_path: Output file path
            
        Returns:
            Success status
        """
        try:
            if format_type == 'youtube':
                return self._export_youtube_format(chapters, output_path)
            elif format_type == 'srt':
                return self._export_srt_format(chapters, output_path)
            elif format_type == 'vtt':
                return self._export_vtt_format(chapters, output_path)
            elif format_type == 'csv':
                return self._export_csv_format(chapters, output_path)
            elif format_type == 'json':
                return self._export_json_format(chapters, output_path)
            elif format_type == 'txt':
                return self._export_text_format(chapters, output_path)
            else:
                logger.error(f"Unsupported format: {format_type}")
                return False
                
        except Exception as e:
            logger.error(f"Error exporting to {format_type}: {e}")
            return False
    
    def _export_youtube_format(self, chapters: List['Chapter'], output_path: str) -> bool:
        """Export in YouTube chapters format"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                for chapter in chapters:
                    timestamp = self._format_timestamp(chapter.start_time, 'youtube')
                    f.write(f"{timestamp} {chapter.title}\\n")
            return True
        except Exception as e:
            logger.error(f"Error exporting YouTube format: {e}")
            return False
    
    def _export_srt_format(self, chapters: List['Chapter'], output_path: str) -> bool:
        """Export in SRT subtitle format"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                for i, chapter in enumerate(chapters, 1):
                    start_time = self._format_timestamp(chapter.start_time, 'srt')
                    end_time = self._format_timestamp(chapter.end_time, 'srt')
                    
                    f.write(f"{i}\\n")
                    f.write(f"{start_time} --> {end_time}\\n")
                    f.write(f"{chapter.title}\\n")
                    if chapter.description:
                        f.write(f"{chapter.description}\\n")
                    f.write("\\n")
            return True
        except Exception as e:
            logger.error(f"Error exporting SRT format: {e}")
            return False
    
    def _export_vtt_format(self, chapters: List['Chapter'], output_path: str) -> bool:
        """Export in WebVTT format"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("WEBVTT\\n\\n")
                
                for chapter in chapters:
                    start_time = self._format_timestamp(chapter.start_time, 'vtt')
                    end_time = self._format_timestamp(chapter.end_time, 'vtt')
                    
                    f.write(f"{start_time} --> {end_time}\\n")
                    f.write(f"{chapter.title}\\n")
                    if chapter.description:
                        f.write(f"{chapter.description}\\n")
                    f.write("\\n")
            return True
        except Exception as e:
            logger.error(f"Error exporting VTT format: {e}")
            return False
    
    def _export_csv_format(self, chapters: List['Chapter'], output_path: str) -> bool:
        """Export in CSV format"""
        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Header
                writer.writerow([
                    'Chapter', 'Title', 'Start Time', 'End Time', 
                    'Duration', 'Description', 'Keywords'
                ])
                
                # Data
                for chapter in chapters:
                    start_formatted = self._format_timestamp(chapter.start_time, 'csv')
                    end_formatted = self._format_timestamp(chapter.end_time, 'csv')
                    duration = chapter.end_time - chapter.start_time
                    keywords_str = ', '.join(chapter.keywords) if hasattr(chapter, 'keywords') and chapter.keywords else ''
                    
                    writer.writerow([
                        chapter.id,
                        chapter.title,
                        start_formatted,
                        end_formatted,
                        f"{duration:.1f}s",
                        getattr(chapter, 'description', ''),
                        keywords_str
                    ])
            return True
        except Exception as e:
            logger.error(f"Error exporting CSV format: {e}")
            return False
    
    def _export_json_format(self, chapters: List['Chapter'], output_path: str) -> bool:
        """Export in JSON format"""
        try:
            export_data = {
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'total_chapters': len(chapters)
                },
                'chapters': []
            }
            
            for chapter in chapters:
                chapter_data = {
                    'id': chapter.id,
                    'title': chapter.title,
                    'start_time': chapter.start_time,
                    'end_time': chapter.end_time,
                    'duration': chapter.end_time - chapter.start_time,
                    'description': getattr(chapter, 'description', ''),
                    'keywords': getattr(chapter, 'keywords', []),
                    'confidence': getattr(chapter, 'confidence', 0.0)
                }
                export_data['chapters'].append(chapter_data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            logger.error(f"Error exporting JSON format: {e}")
            return False
    
    def _export_text_format(self, chapters: List['Chapter'], output_path: str) -> bool:
        """Export in simple text format"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("Video Chapters\\n")
                f.write("="*50 + "\\n\\n")
                
                for chapter in chapters:
                    timestamp = self._format_timestamp(chapter.start_time, 'youtube')
                    duration = chapter.end_time - chapter.start_time
                    
                    f.write(f"Chapter {chapter.id}: {chapter.title}\\n")
                    f.write(f"Time: {timestamp} (Duration: {duration:.1f}s)\\n")
                    
                    if hasattr(chapter, 'description') and chapter.description:
                        f.write(f"Description: {chapter.description}\\n")
                    
                    if hasattr(chapter, 'keywords') and chapter.keywords:
                        f.write(f"Keywords: {', '.join(chapter.keywords)}\\n")
                    
                    f.write("\\n")
            return True
        except Exception as e:
            logger.error(f"Error exporting text format: {e}")
            return False
    
    def _format_timestamp(self, seconds: float, format_type: str) -> str:
        """Format timestamp for different formats"""
        try:
            if format_type == 'youtube':
                # YouTube format: M:SS or H:MM:SS
                minutes = int(seconds // 60)
                secs = int(seconds % 60)
                if minutes >= 60:
                    hours = minutes // 60
                    minutes = minutes % 60
                    return f"{hours}:{minutes:02d}:{secs:02d}"
                return f"{minutes}:{secs:02d}"
            
            elif format_type in ['srt', 'vtt']:
                # Subtitle format: HH:MM:SS,mmm or HH:MM:SS.mmm
                hours = int(seconds // 3600)
                minutes = int((seconds % 3600) // 60)
                secs = int(seconds % 60)
                millisecs = int((seconds % 1) * 1000)
                
                separator = ',' if format_type == 'srt' else '.'
                return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millisecs:03d}"
            
            elif format_type == 'csv':
                # CSV format: HH:MM:SS
                hours = int(seconds // 3600)
                minutes = int((seconds % 3600) // 60)
                secs = int(seconds % 60)
                return f"{hours:02d}:{minutes:02d}:{secs:02d}"
            
            else:
                # Default format
                return str(seconds)
                
        except Exception as e:
            logger.error(f"Error formatting timestamp: {e}")
            return str(seconds)

def validate_export_file(file_path: str, format_type: str) -> Dict[str, Any]:
    """
    Validate exported file
    
    Args:
        file_path: Path to exported file
        format_type: Expected format type
        
    Returns:
        Validation results
    """
    try:
        path = Path(file_path)
        
        if not path.exists():
            return {'valid': False, 'error': 'File does not exist'}
        
        file_size = path.stat().st_size
        if file_size == 0:
            return {'valid': False, 'error': 'File is empty'}
        
        # Basic validation based on format
        if format_type == 'json':
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return {'valid': True, 'chapters_count': len(data.get('chapters', []))}
            except json.JSONDecodeError:
                return {'valid': False, 'error': 'Invalid JSON format'}
        
        elif format_type == 'csv':
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    rows = list(reader)
                return {'valid': True, 'rows': len(rows) - 1}  # Exclude header
            except Exception:
                return {'valid': False, 'error': 'Invalid CSV format'}
        
        else:
            # Text-based validation
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                return {'valid': True, 'content_length': len(content)}
            except UnicodeDecodeError:
                return {'valid': False, 'error': 'Text encoding error'}
        
    except Exception as e:
        return {'valid': False, 'error': str(e)}

def convert_chapters_to_dict(chapters: List['Chapter']) -> List[Dict[str, Any]]:
    """
    Convert chapter objects to dictionary format
    
    Args:
        chapters: List of chapter objects
        
    Returns:
        List of chapter dictionaries
    """
    try:
        chapter_dicts = []
        
        for chapter in chapters:
            chapter_dict = {
                'id': chapter.id,
                'title': chapter.title,
                'start_time': chapter.start_time,
                'end_time': chapter.end_time,
                'duration': chapter.end_time - chapter.start_time
            }
            
            # Add optional fields if they exist
            if hasattr(chapter, 'description'):
                chapter_dict['description'] = chapter.description
            if hasattr(chapter, 'keywords'):
                chapter_dict['keywords'] = chapter.keywords
            if hasattr(chapter, 'confidence'):
                chapter_dict['confidence'] = chapter.confidence
            
            chapter_dicts.append(chapter_dict)
        
        return chapter_dicts
        
    except Exception as e:
        logger.error(f"Error converting chapters to dict: {e}")
        return []

def format_duration(seconds: float) -> str:
    """
    Format duration in a human-readable way
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        Formatted duration string
    """
    try:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        
        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"
            
    except Exception:
        return f"{seconds:.1f}s"

# Test the module
if __name__ == "__main__":
    print("Export Utils module loaded successfully")
    
    # Test timestamp formatting
    exporter = ChapterExporter()
    test_time = 125.5
    
    formats = ['youtube', 'srt', 'vtt', 'csv']
    for fmt in formats:
        formatted = exporter._format_timestamp(test_time, fmt)
        print(f"{fmt}: {formatted}")
    
    print(f"Duration: {format_duration(3665)}")  # Should be "1h 1m 5s"