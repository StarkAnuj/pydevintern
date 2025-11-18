"""
Test cases for Video Chapter Generator

Basic tests to verify functionality and installation.
"""

import pytest
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test that all required modules can be imported"""
    try:
        import whisper
        import moviepy
        import nltk
        from sentence_transformers import SentenceTransformer
        import librosa
        import soundfile
        assert True
    except ImportError as e:
        pytest.fail(f"Import failed: {e}")

def test_config():
    """Test configuration loading and validation"""
    from config.settings import get_config, validate_config
    
    # Test default config
    config = get_config()
    assert config is not None
    assert validate_config(config)
    
    # Test custom config
    custom_config = get_config({'whisper_model': 'small'})
    assert custom_config['whisper_model'] == 'small'
    assert validate_config(custom_config)

def test_chapter_generator():
    """Test chapter generator initialization"""
    from src.chapter_generator import VideoChapterGenerator
    
    generator = VideoChapterGenerator()
    assert generator is not None
    assert generator.config is not None

def test_audio_processor():
    """Test audio processor initialization"""
    from src.audio_processor import AudioProcessor
    from config.settings import get_config
    
    processor = AudioProcessor(get_config())
    assert processor is not None

def test_content_analyzer():
    """Test content analyzer initialization"""
    from src.content_analyzer import ContentAnalyzer
    from config.settings import get_config
    
    analyzer = ContentAnalyzer(get_config())
    assert analyzer is not None

def test_video_utils():
    """Test video utilities"""
    from src.utils.video_utils import format_duration, format_timestamp
    
    # Test duration formatting
    assert format_duration(125) == "2:05"
    assert format_duration(3665) == "1:01:05"
    
    # Test timestamp formatting
    assert format_timestamp(125, 'youtube') == "2:05"
    assert format_timestamp(125, 'srt') == "00:02:05,000"

def test_chapter_formatter():
    """Test chapter formatter initialization"""
    from src.chapter_formatter import ChapterFormatter
    from config.settings import get_config
    
    formatter = ChapterFormatter(get_config())
    assert formatter is not None

if __name__ == "__main__":
    # Run tests manually if executed directly
    print("Running basic tests...")
    
    try:
        test_imports()
        print("✓ Imports test passed")
    except Exception as e:
        print(f"✗ Imports test failed: {e}")
    
    try:
        test_config()
        print("✓ Config test passed")
    except Exception as e:
        print(f"✗ Config test failed: {e}")
    
    try:
        test_chapter_generator()
        print("✓ Chapter generator test passed")
    except Exception as e:
        print(f"✗ Chapter generator test failed: {e}")
    
    try:
        test_video_utils()
        print("✓ Video utils test passed")
    except Exception as e:
        print(f"✗ Video utils test failed: {e}")
    
    print("\nAll basic tests completed!")