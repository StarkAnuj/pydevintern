"""
Demo Runner for Video Chapter Generator

This module contains demonstration scripts for testing the system.
"""

import sys
from pathlib import Path
import time

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def run_simple_demo():
    """Run a simple demonstration with sample data"""
    try:
        from src.chapter_generator import VideoChapterGenerator
        
        print("🎬 Video Chapter Generator - Simple Demo")
        print("=" * 50)
        
        # Check for sample videos
        data_dir = Path('data')
        if not data_dir.exists():
            data_dir.mkdir()
        
        video_files = list(data_dir.glob('*.mp4')) + list(data_dir.glob('*.avi'))
        
        if not video_files:
            print("❌ No video files found in 'data' directory")
            print("💡 Copy a video file to the 'data' directory and run again")
            return False
        
        # Process first video file
        video_path = video_files[0]
        print(f"📹 Processing: {video_path.name}")
        
        generator = VideoChapterGenerator()
        start_time = time.time()
        
        chapters = generator.generate_chapters(str(video_path))
        
        processing_time = time.time() - start_time
        
        print(f"\n✅ Generated {len(chapters)} chapters in {processing_time:.1f}s")
        print("\n📊 Chapter Results:")
        print("-" * 30)
        
        for i, chapter in enumerate(chapters, 1):
            minutes = int(chapter.start_time // 60)
            seconds = int(chapter.start_time % 60)
            print(f"{i:2d}. {minutes:2d}:{seconds:02d} - {chapter.title}")
        
        # Export results
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)
        
        # Save YouTube format
        youtube_content = []
        for chapter in chapters:
            minutes = int(chapter.start_time // 60)
            seconds = int(chapter.start_time % 60)
            youtube_content.append(f"{minutes:02d}:{seconds:02d} {chapter.title}")
        
        output_file = output_dir / f"{video_path.stem}_demo_chapters.txt"
        output_file.write_text('\n'.join(youtube_content), encoding='utf-8')
        
        print(f"\n💾 Results saved to: {output_file}")
        print("🎉 Demo completed successfully!")
        
        return True
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return False

def run_web_demo():
    """Launch the web interface demo"""
    try:
        from web_interface import app
        
        print("🌐 Starting Web Demo Interface...")
        print("   📍 URL: http://localhost:5000")
        print("   ⏹️  Press Ctrl+C to stop")
        print()
        
        app.run(host='0.0.0.0', port=5000, debug=True)
        
    except ImportError:
        print("❌ Web interface not available")
        print("💡 Install Flask: pip install flask")
    except KeyboardInterrupt:
        print("\n👋 Web demo stopped")

def run_full_demo():
    """Run the complete demonstration sequence"""
    print("🎬 Video Chapter Generator - Complete Demo")
    print("=" * 60)
    
    # System info
    print("📋 System Information:")
    print(f"   🐍 Python: {sys.version.split()[0]}")
    print(f"   📁 Working Directory: {Path.cwd()}")
    print()
    
    # Check dependencies
    print("📦 Checking Dependencies...")
    try:
        import moviepy
        import whisper
        import sentence_transformers
        print("   ✅ All core dependencies available")
    except ImportError as e:
        print(f"   ❌ Missing dependency: {e}")
        print("   💡 Run: pip install -r requirements-prod.txt")
        return False
    
    print()
    
    # Run simple demo
    success = run_simple_demo()
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 Demo completed successfully!")
        print("\n💡 Next steps:")
        print("   • Process your own videos: python main.py your_video.mp4")
        print("   • Try web interface: python main.py --web")
        print("   • Run tests: python main.py --test")
    
    return success

if __name__ == '__main__':
    run_full_demo()