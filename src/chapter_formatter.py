"""
Chapter Formatting and Export Module

Handles exporting chapters in various formats including YouTube,
SRT, VTT, CSV, and JSON.
"""

import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
import json
import csv
from datetime import datetime

logger = logging.getLogger(__name__)

class ChapterFormatter:
    """Handles chapter export in multiple formats"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize chapter formatter
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.output_dir = Path(config['output_dir'])
        
    def export(self, chapters: List['Chapter'], format_type: str, 
              output_path: Optional[str] = None) -> str:
        """
        Export chapters in specified format
        
        Args:
            chapters: List of Chapter objects
            format_type: Export format (youtube, srt, vtt, csv, json)
            output_path: Output file path (optional)
            
        Returns:
            Path to exported file
        """
        try:
            if not chapters:
                raise ValueError("No chapters to export")
            
            # Generate output path if not provided
            if output_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"chapters_{timestamp}.{format_type}"
                output_path = self.output_dir / filename
            else:
                output_path = Path(output_path)
            
            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Export based on format
            if format_type == 'youtube':
                self._export_youtube(chapters, output_path)
            elif format_type == 'srt':
                self._export_srt(chapters, output_path)
            elif format_type == 'vtt':
                self._export_vtt(chapters, output_path)
            elif format_type == 'csv':
                self._export_csv(chapters, output_path)
            elif format_type == 'json':
                self._export_json(chapters, output_path)
            else:
                raise ValueError(f"Unsupported format: {format_type}")
            
            logger.info(f"Chapters exported to: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Error exporting chapters: {e}")
            raise
    
    def _export_youtube(self, chapters: List['Chapter'], output_path: Path) -> None:
        """
        Export chapters in YouTube format
        
        Args:
            chapters: List of chapters
            output_path: Output file path
        """
        try:
            from .utils.video_utils import format_timestamp
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("# Video Chapters\n\n")
                
                for chapter in chapters:
                    timestamp = format_timestamp(chapter.start_time, 'youtube')
                    f.write(f"{timestamp} {chapter.title}\n")
                
                # Add metadata
                f.write(f"\n# Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Total chapters: {len(chapters)}\n")
                
        except Exception as e:
            logger.error(f"Error exporting YouTube format: {e}")
            raise
    
    def _export_srt(self, chapters: List['Chapter'], output_path: Path) -> None:
        """
        Export chapters as SRT subtitle file
        
        Args:
            chapters: List of chapters
            output_path: Output file path
        """
        try:
            from .utils.video_utils import format_timestamp
            
            with open(output_path, 'w', encoding='utf-8') as f:
                for i, chapter in enumerate(chapters, 1):
                    start_time = format_timestamp(chapter.start_time, 'srt')
                    end_time = format_timestamp(chapter.end_time, 'srt')
                    
                    f.write(f"{i}\n")
                    f.write(f"{start_time} --> {end_time}\n")
                    f.write(f"Chapter {chapter.id}: {chapter.title}\n")
                    
                    if chapter.description:
                        f.write(f"{chapter.description}\n")
                    
                    f.write("\n")
                    
        except Exception as e:
            logger.error(f"Error exporting SRT format: {e}")
            raise
    
    def _export_vtt(self, chapters: List['Chapter'], output_path: Path) -> None:
        """
        Export chapters as WebVTT file
        
        Args:
            chapters: List of chapters
            output_path: Output file path
        """
        try:
            from .utils.video_utils import format_timestamp
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("WEBVTT\n")
                f.write("Kind: chapters\n")
                f.write("Language: en\n\n")
                
                for chapter in chapters:
                    start_time = format_timestamp(chapter.start_time, 'vtt')
                    end_time = format_timestamp(chapter.end_time, 'vtt')
                    
                    f.write(f"{start_time} --> {end_time}\n")
                    f.write(f"{chapter.title}\n")
                    
                    if chapter.description:
                        f.write(f"{chapter.description}\n")
                    
                    f.write("\n")
                    
        except Exception as e:
            logger.error(f"Error exporting VTT format: {e}")
            raise
    
    def _export_csv(self, chapters: List['Chapter'], output_path: Path) -> None:
        """
        Export chapters as CSV file for video editors
        
        Args:
            chapters: List of chapters
            output_path: Output file path
        """
        try:
            from .utils.video_utils import format_duration, format_timestamp
            
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Write header
                writer.writerow([
                    'Chapter', 'Title', 'Start Time', 'End Time', 'Duration',
                    'Start (seconds)', 'End (seconds)', 'Description', 'Keywords'
                ])
                
                # Write chapters
                for chapter in chapters:
                    start_formatted = format_timestamp(chapter.start_time, 'csv')
                    end_formatted = format_timestamp(chapter.end_time, 'csv')
                    duration_formatted = format_duration(chapter.duration)
                    keywords_str = ', '.join(chapter.keywords) if chapter.keywords else ''
                    
                    writer.writerow([
                        chapter.id,
                        chapter.title,
                        start_formatted,
                        end_formatted,
                        duration_formatted,
                        chapter.start_time,
                        chapter.end_time,
                        chapter.description,
                        keywords_str
                    ])
                    
        except Exception as e:
            logger.error(f"Error exporting CSV format: {e}")
            raise
    
    def _export_json(self, chapters: List['Chapter'], output_path: Path) -> None:
        """
        Export chapters as JSON metadata
        
        Args:
            chapters: List of chapters
            output_path: Output file path
        """
        try:
            # Create comprehensive JSON structure
            export_data = {
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'generator': 'Video Chapter Generator v1.0',
                    'total_chapters': len(chapters),
                    'config': {
                        'model': self.config.get('whisper_model', 'base'),
                        'language': self.config.get('language', 'auto'),
                        'min_duration': self.config.get('min_chapter_duration', 30),
                        'max_duration': self.config.get('max_chapter_duration', 600)
                    }
                },
                'chapters': []
            }
            
            # Add chapter data
            for chapter in chapters:
                chapter_data = {
                    'id': chapter.id,
                    'title': chapter.title,
                    'start_time': chapter.start_time,
                    'end_time': chapter.end_time,
                    'duration': chapter.duration,
                    'description': chapter.description,
                    'keywords': chapter.keywords,
                    'confidence': chapter.confidence
                }
                export_data['chapters'].append(chapter_data)
            
            # Calculate summary statistics
            total_duration = sum(c.duration for c in chapters)
            avg_duration = total_duration / len(chapters) if chapters else 0
            
            export_data['summary'] = {
                'total_duration': total_duration,
                'average_duration': avg_duration,
                'shortest_chapter': min(chapters, key=lambda c: c.duration).duration if chapters else 0,
                'longest_chapter': max(chapters, key=lambda c: c.duration).duration if chapters else 0,
                'average_confidence': sum(c.confidence for c in chapters) / len(chapters) if chapters else 0
            }
            
            # Write JSON file
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
                
        except Exception as e:
            logger.error(f"Error exporting JSON format: {e}")
            raise
    
    def export_multiple_formats(self, chapters: List['Chapter'], 
                              formats: List[str], base_name: Optional[str] = None) -> Dict[str, str]:
        """
        Export chapters in multiple formats
        
        Args:
            chapters: List of chapters
            formats: List of format types to export
            base_name: Base name for output files
            
        Returns:
            Dictionary mapping format to output file path
        """
        try:
            if base_name is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                base_name = f"chapters_{timestamp}"
            
            exported_files = {}
            
            for format_type in formats:
                try:
                    output_path = self.output_dir / f"{base_name}.{format_type}"
                    exported_path = self.export(chapters, format_type, output_path)
                    exported_files[format_type] = exported_path
                    
                except Exception as e:
                    logger.error(f"Error exporting {format_type}: {e}")
                    exported_files[format_type] = f"ERROR: {e}"
            
            logger.info(f"Exported {len(exported_files)} formats")
            return exported_files
            
        except Exception as e:
            logger.error(f"Error exporting multiple formats: {e}")
            raise
    
    def create_preview_export(self, chapters: List['Chapter']) -> str:
        """
        Create a preview export showing first few chapters
        
        Args:
            chapters: List of chapters
            
        Returns:
            Preview text
        """
        try:
            from .utils.video_utils import format_timestamp, format_duration
            
            preview_lines = []
            preview_lines.append("# Chapter Preview")
            preview_lines.append("=" * 50)
            
            # Show first 3 chapters
            for i, chapter in enumerate(chapters[:3]):
                timestamp = format_timestamp(chapter.start_time, 'youtube')
                duration = format_duration(chapter.duration)
                
                preview_lines.append(f"\n{i+1}. {chapter.title}")
                preview_lines.append(f"   Time: {timestamp} (Duration: {duration})")
                
                if chapter.description:
                    preview_lines.append(f"   Description: {chapter.description}")
                
                if chapter.keywords:
                    preview_lines.append(f"   Keywords: {', '.join(chapter.keywords[:3])}")
            
            if len(chapters) > 3:
                preview_lines.append(f"\n... and {len(chapters) - 3} more chapters")
            
            # Summary
            total_duration = sum(c.duration for c in chapters)
            preview_lines.append(f"\nTotal: {len(chapters)} chapters, {format_duration(total_duration)}")
            
            return '\n'.join(preview_lines)
            
        except Exception as e:
            logger.error(f"Error creating preview: {e}")
            return "Error generating preview"
    
    def validate_export(self, export_path: str, format_type: str) -> Dict[str, Any]:
        """
        Validate exported file
        
        Args:
            export_path: Path to exported file
            format_type: Format type
            
        Returns:
            Validation results
        """
        try:
            path = Path(export_path)
            
            if not path.exists():
                return {'valid': False, 'error': 'File does not exist'}
            
            file_size = path.stat().st_size
            if file_size == 0:
                return {'valid': False, 'error': 'File is empty'}
            
            # Format-specific validation
            if format_type == 'json':
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    return {
                        'valid': True,
                        'chapters_count': len(data.get('chapters', [])),
                        'file_size': file_size
                    }
                except json.JSONDecodeError as e:
                    return {'valid': False, 'error': f'Invalid JSON: {e}'}
            
            elif format_type == 'csv':
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        reader = csv.reader(f)
                        rows = list(reader)
                    return {
                        'valid': True,
                        'rows': len(rows) - 1,  # Exclude header
                        'file_size': file_size
                    }
                except Exception as e:
                    return {'valid': False, 'error': f'Invalid CSV: {e}'}
            
            else:
                # Basic text file validation
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    lines = content.strip().split('\n')
                    return {
                        'valid': True,
                        'lines': len(lines),
                        'file_size': file_size,
                        'encoding': 'utf-8'
                    }
                except UnicodeDecodeError:
                    return {'valid': False, 'error': 'Encoding error'}
            
        except Exception as e:
            return {'valid': False, 'error': f'Validation error: {e}'}

# Export format templates
EXPORT_TEMPLATES = {
    'youtube_description': """
Video Chapters:
{chapters}

Generated automatically using AI-powered chapter detection.
Timestamps are approximate and may be adjusted for optimal viewing.
""",
    
    'video_editor_notes': """
Chapter Markers for Video Editing:

{chapters}

Notes:
- Timestamps are in HH:MM:SS format
- Use these as rough guides for editing cuts
- Adjust timing as needed for smooth transitions
- Consider fade-in/fade-out effects at chapter boundaries
""",
    
    'podcast_description': """
Episode Chapters:
{chapters}

Show Notes:
- Chapters generated using speech analysis
- Jump to any topic using the timestamps
- Full transcript available upon request
"""
}

def get_export_template(template_name: str, chapters: List['Chapter']) -> str:
    """
    Get formatted export template
    
    Args:
        template_name: Template name
        chapters: List of chapters
        
    Returns:
        Formatted template string
    """
    try:
        from .utils.video_utils import format_timestamp
        
        template = EXPORT_TEMPLATES.get(template_name, "")
        
        if not template:
            return ""
        
        # Format chapters for template
        chapter_lines = []
        for chapter in chapters:
            timestamp = format_timestamp(chapter.start_time, 'youtube')
            chapter_lines.append(f"{timestamp} {chapter.title}")
        
        chapters_text = '\n'.join(chapter_lines)
        
        return template.format(chapters=chapters_text)
        
    except Exception as e:
        logger.error(f"Error formatting template: {e}")
        return ""

# Test the module
if __name__ == "__main__":
    print("ChapterFormatter module loaded successfully")