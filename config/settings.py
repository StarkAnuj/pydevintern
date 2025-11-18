"""
Configuration settings for Video Chapter Generator

This module provides safe, validated configuration management
for the Video Chapter Generator system.
"""

import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get project root directory safely
PROJECT_ROOT = Path(__file__).parent.parent.absolute()

# Default configuration - safe defaults that won't harm the system
DEFAULT_CONFIG = {
    # Chapter generation settings
    'min_chapter_duration': 30,      # Minimum chapter duration in seconds
    'max_chapter_duration': 600,     # Maximum chapter duration in seconds  
    'target_chapter_count': 8,       # Target number of chapters
    'similarity_threshold': 0.65,    # Similarity threshold for topic changes
    
    # Whisper settings (conservative defaults)
    'whisper_model': 'base',         # Start with base model for safety
    'language': 'auto',              # Auto-detect language
    'temperature': 0.0,              # Conservative temperature
    'beam_size': 5,                  # Standard beam size
    
    # Audio processing settings
    'sample_rate': 16000,            # Standard sample rate for Whisper
    'chunk_length': 30,              # Chunk length for processing (seconds)
    'overlap_length': 5,             # Overlap between chunks (seconds)
    
    # Content analysis settings
    'sentence_window': 3,            # Number of sentences to group for analysis
    'topic_shift_threshold': 0.3,    # Threshold for detecting topic shifts
    'keyword_extraction_count': 5,   # Number of keywords to extract per chapter
    
    # Scene detection settings (disabled by default for safety)
    'enable_scene_detection': False,
    'scene_threshold': 0.3,          # Threshold for scene changes
    'min_scene_duration': 2,         # Minimum scene duration in seconds
    
    # Export settings
    'default_export_format': 'youtube',
    'include_descriptions': True,
    'generate_thumbnails': False,     # Disabled by default
    'max_title_length': 80,
    'max_description_length': 200,
    
    # Performance settings (safe defaults)
    'use_gpu': False,                # Disabled by default for compatibility
    'num_threads': None,             # Auto-detect
    'batch_size': 8,                 # Conservative batch size
    
    # Safe file paths (relative to project root)
    'temp_dir': PROJECT_ROOT / 'temp',
    'output_dir': PROJECT_ROOT / 'output',
    'cache_dir': PROJECT_ROOT / 'cache',
    'data_dir': PROJECT_ROOT / 'data'
}

# Supported languages (subset of Whisper languages)
SUPPORTED_LANGUAGES = {
    'auto': 'Auto-detect',
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'ja': 'Japanese',
    'ko': 'Korean',
    'zh': 'Chinese',
    'ar': 'Arabic',
    'hi': 'Hindi',
    'nl': 'Dutch',
    'tr': 'Turkish',
    'pl': 'Polish',
    'sv': 'Swedish'
}

# Export format configurations
EXPORT_FORMATS = {
    'youtube': {
        'extension': 'txt',
        'timestamp_format': '%M:%S',
        'include_descriptions': False,
        'description': 'YouTube chapter format (HH:MM Title)'
    },
    'srt': {
        'extension': 'srt',
        'timestamp_format': '%H:%M:%S,%f',
        'include_descriptions': True,
        'description': 'SubRip subtitle format'
    },
    'vtt': {
        'extension': 'vtt',
        'timestamp_format': '%H:%M:%S.%f',
        'include_descriptions': True,
        'description': 'WebVTT subtitle format'
    },
    'csv': {
        'extension': 'csv',
        'timestamp_format': '%H:%M:%S',
        'include_descriptions': True,
        'description': 'CSV format for video editors'
    },
    'json': {
        'extension': 'json',
        'timestamp_format': 'seconds',
        'include_descriptions': True,
        'description': 'JSON metadata format'
    }
}

# Whisper model sizes (ordered by complexity)
WHISPER_MODELS = {
    'tiny': {'size': '~39 MB', 'speed': 'Fastest', 'accuracy': 'Lowest'},
    'base': {'size': '~74 MB', 'speed': 'Fast', 'accuracy': 'Good'},
    'small': {'size': '~244 MB', 'speed': 'Medium', 'accuracy': 'Better'},
    'medium': {'size': '~769 MB', 'speed': 'Slow', 'accuracy': 'High'},
    'large': {'size': '~1550 MB', 'speed': 'Slowest', 'accuracy': 'Highest'}
}

def create_safe_directories(config: Dict[str, Any]) -> None:
    """
    Create necessary directories safely without affecting system
    
    Args:
        config: Configuration dictionary
    """
    try:
        # Create project directories safely
        for dir_key in ['temp_dir', 'output_dir', 'cache_dir', 'data_dir']:
            if dir_key in config:
                dir_path = Path(config[dir_key])
                
                # Ensure path is within project directory (security check)
                if not str(dir_path).startswith(str(PROJECT_ROOT)):
                    logger.warning(f"Directory {dir_path} is outside project root. Using safe default.")
                    dir_path = PROJECT_ROOT / dir_key.replace('_dir', '')
                
                dir_path.mkdir(parents=True, exist_ok=True)
                logger.info(f"Created directory: {dir_path}")
                
    except Exception as e:
        logger.error(f"Error creating directories: {e}")
        raise

def get_config(custom_config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Get configuration with optional custom overrides
    
    Args:
        custom_config: Dictionary of custom configuration values
        
    Returns:
        Merged configuration dictionary
    """
    config = DEFAULT_CONFIG.copy()
    
    # Apply custom configuration if provided
    if custom_config:
        config.update(custom_config)
    
    # Validate and create directories safely
    if validate_config(config):
        create_safe_directories(config)
    else:
        logger.error("Invalid configuration provided. Using defaults.")
        config = DEFAULT_CONFIG.copy()
        create_safe_directories(config)
    
    return config

def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate configuration settings for safety
    
    Args:
        config: Configuration dictionary to validate
        
    Returns:
        True if valid, False otherwise
    """
    try:
        # Validate required keys
        required_keys = ['min_chapter_duration', 'max_chapter_duration', 'whisper_model']
        for key in required_keys:
            if key not in config:
                logger.error(f"Missing required configuration key: {key}")
                return False
        
        # Validate ranges
        if config['min_chapter_duration'] >= config['max_chapter_duration']:
            logger.error("min_chapter_duration must be less than max_chapter_duration")
            return False
        
        if config['min_chapter_duration'] < 10:
            logger.error("min_chapter_duration should be at least 10 seconds")
            return False
        
        if not 0 <= config['similarity_threshold'] <= 1:
            logger.error("similarity_threshold must be between 0 and 1")
            return False
        
        # Validate Whisper model
        if config['whisper_model'] not in WHISPER_MODELS:
            logger.error(f"Invalid Whisper model. Must be one of: {list(WHISPER_MODELS.keys())}")
            return False
        
        # Validate language
        if config['language'] != 'auto' and config['language'] not in SUPPORTED_LANGUAGES:
            logger.error(f"Unsupported language: {config['language']}")
            return False
        
        # Validate file paths are safe
        for dir_key in ['temp_dir', 'output_dir', 'cache_dir']:
            if dir_key in config:
                dir_path = Path(config[dir_key])
                if not str(dir_path).startswith(str(PROJECT_ROOT)):
                    logger.warning(f"Directory {dir_path} is outside project root")
        
        return True
        
    except Exception as e:
        logger.error(f"Error validating configuration: {e}")
        return False

def get_model_info(model_name: str) -> Dict[str, str]:
    """
    Get information about a Whisper model
    
    Args:
        model_name: Name of the Whisper model
        
    Returns:
        Dictionary with model information
    """
    return WHISPER_MODELS.get(model_name, {
        'size': 'Unknown',
        'speed': 'Unknown', 
        'accuracy': 'Unknown'
    })

def get_supported_formats() -> Dict[str, str]:
    """
    Get list of supported export formats
    
    Returns:
        Dictionary of format names and descriptions
    """
    return {fmt: info['description'] for fmt, info in EXPORT_FORMATS.items()}

# Example usage and testing
if __name__ == "__main__":
    # Test configuration
    config = get_config()
    print("Default configuration loaded successfully!")
    print(f"Project root: {PROJECT_ROOT}")
    print(f"Temp directory: {config['temp_dir']}")
    print(f"Output directory: {config['output_dir']}")
    
    # Test custom configuration
    custom_config = get_config({
        'whisper_model': 'small',
        'min_chapter_duration': 60
    })
    print(f"Custom Whisper model: {custom_config['whisper_model']}")
    print(f"Custom min duration: {custom_config['min_chapter_duration']}")