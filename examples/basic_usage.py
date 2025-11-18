"""
Example usage of Video Chapter Generator

This example demonstrates how to use the Video Chapter Generator
programmatically to generate chapters for a video file.
"""

import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

def basic_example():
    """Basic example of chapter generation"""
    print("Video Chapter Generator - Basic Example")
    print("=" * 50)
    
    # This example shows how you would use the generator
    # Note: You need a real video file to test this
    
    from src.chapter_generator import VideoChapterGenerator
    
    # Initialize with default configuration
    generator = VideoChapterGenerator()
    
    # Show configuration
    print("Configuration:")
    for key, value in generator.config.items():
        if not key.endswith('_dir'):  # Skip directory paths
            print(f"  {key}: {value}")
    
    print("\nTo use this example:")
    print("1. Place a video file in the 'data' directory")
    print("2. Update the video_path variable below")
    print("3. Run this script")
    
    # Example video path - update this with your actual video
    video_path = "data/sample_video.mp4"  # Update this path!
    
    if not Path(video_path).exists():
        print(f"\n❌ Video file not found: {video_path}")
        print("Please add a sample video file to test the generator.")
        return
    
    try:
        print(f"\n🎬 Processing video: {video_path}")
        
        # Generate chapters
        chapters = generator.generate_chapters(video_path)
        
        print(f"\n✅ Generated {len(chapters)} chapters!")
        
        # Show chapters
        print("\nChapters:")
        for chapter in chapters:
            duration = chapter.end_time - chapter.start_time
            print(f"  {chapter.id:2d}. {chapter.title}")
            print(f"      Time: {chapter.start_time:.1f}s - {chapter.end_time:.1f}s ({duration:.1f}s)")
            if chapter.description:
                print(f"      Desc: {chapter.description[:80]}...")
            print()
        
        # Export chapters
        formats = ['youtube', 'json']
        print("📁 Exporting chapters...")
        
        for format_type in formats:
            try:
                output_path = generator.export_chapters(chapters, format_type)
                print(f"  ✅ {format_type.upper()}: {output_path}")
            except Exception as e:
                print(f"  ❌ {format_type.upper()}: {e}")
        
        # Show summary
        summary = generator.get_chapter_summary()
        print("\n📊 Summary:")
        print(f"  Total chapters: {summary['total_chapters']}")
        print(f"  Average duration: {summary['average_duration']:.1f}s")
        print(f"  Video duration: {summary['video_info']['duration']:.1f}s")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure you have a valid video file and all dependencies installed.")

def advanced_example():
    """Advanced example with custom configuration"""
    print("\nVideo Chapter Generator - Advanced Example")
    print("=" * 50)
    
    from src.chapter_generator import VideoChapterGenerator
    
    # Custom configuration
    custom_config = {
        'whisper_model': 'small',           # Better accuracy
        'language': 'en',                   # Force English
        'min_chapter_duration': 60,         # Longer minimum chapters
        'max_chapter_duration': 300,        # Shorter maximum chapters
        'target_chapter_count': 6,          # Fewer chapters
        'similarity_threshold': 0.7         # Higher similarity threshold
    }
    
    # Initialize with custom config
    generator = VideoChapterGenerator(custom_config)
    
    print("Custom Configuration:")
    for key, value in custom_config.items():
        print(f"  {key}: {value}")
    
    print("\nThis configuration will:")
    print("- Use 'small' Whisper model for better accuracy")
    print("- Force English language detection")
    print("- Create 1-5 minute chapters")
    print("- Target 6 chapters total")
    print("- Use stricter similarity threshold")

def utility_examples():
    """Examples of using utility functions"""
    print("\nUtility Functions Examples")
    print("=" * 30)
    
    from src.utils.video_utils import format_duration, format_timestamp
    
    # Duration formatting
    test_durations = [45, 125, 3665, 7890]
    print("Duration formatting:")
    for seconds in test_durations:
        formatted = format_duration(seconds)
        print(f"  {seconds}s → {formatted}")
    
    # Timestamp formatting
    print("\nTimestamp formatting:")
    test_time = 125.5
    formats = ['youtube', 'srt', 'vtt', 'seconds']
    
    for fmt in formats:
        formatted = format_timestamp(test_time, fmt)
        print(f"  {fmt}: {formatted}")

if __name__ == "__main__":
    # Run examples
    try:
        basic_example()
        print("\n" + "="*70)
        advanced_example()
        print("\n" + "="*70)
        utility_examples()
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all dependencies are installed:")
        print("pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()