"""
Video Chapter Generator - Command Line Interface

Main entry point for the Video Chapter Generator application.
Provides both CLI and programmatic interfaces.
"""

import logging
import sys
from typing import Optional, Dict, Any, List
from pathlib import Path
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

console = Console()

@click.group()
@click.version_option(version='1.0.0')
def cli():
    """Video Chapter Generator - AI-powered video chapter detection."""
    pass

@cli.command()
@click.argument('input_video', type=click.Path(exists=True, path_type=Path))
@click.option('--output', '-o', type=click.Path(path_type=Path), 
              help='Output file path (auto-generated if not specified)')
@click.option('--format', '-f', 'output_format', 
              type=click.Choice(['youtube', 'srt', 'vtt', 'csv', 'json']), 
              default='youtube', help='Output format')
@click.option('--model', '-m', 
              type=click.Choice(['tiny', 'base', 'small', 'medium', 'large']),
              default='base', help='Whisper model size')
@click.option('--language', '-l', default='auto', 
              help='Audio language (auto-detect if not specified)')
@click.option('--min-duration', type=int, default=30,
              help='Minimum chapter duration in seconds')
@click.option('--max-duration', type=int, default=600,
              help='Maximum chapter duration in seconds')
@click.option('--target-chapters', type=int, default=8,
              help='Target number of chapters')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.option('--preview', '-p', is_flag=True, help='Show preview before generating')
@click.option('--all-formats', is_flag=True, help='Export in all available formats')
def generate(input_video: Path, output: Optional[Path], output_format: str,
            model: str, language: str, min_duration: int, max_duration: int,
            target_chapters: int, verbose: bool, preview: bool, all_formats: bool):
    """Generate chapters for a video file."""
    
    try:
        # Set up logging level
        if verbose:
            logging.getLogger().setLevel(logging.DEBUG)
        
        # Show header
        console.print(Panel.fit(
            "[bold blue]Video Chapter Generator[/bold blue]\n"
            "[dim]AI-powered chapter detection and generation[/dim]",
            style="blue"
        ))
        
        # Validate input
        if not input_video.exists():
            console.print(f"[red]Error: Video file not found: {input_video}[/red]")
            sys.exit(1)
        
        # Show file info
        file_size = input_video.stat().st_size / (1024 * 1024)  # MB
        console.print(f"\n[green]Input:[/green] {input_video.name} ({file_size:.1f} MB)")
        
        # Configuration
        config = {
            'whisper_model': model,
            'language': language,
            'min_chapter_duration': min_duration,
            'max_chapter_duration': max_duration,
            'target_chapter_count': target_chapters
        }
        
        # Show configuration if verbose
        if verbose:
            config_table = Table(title="Configuration")
            config_table.add_column("Setting", style="cyan")
            config_table.add_column("Value", style="green")
            
            for key, value in config.items():
                config_table.add_row(key, str(value))
            
            console.print(config_table)
        
        # Preview mode
        if preview:
            from src.utils.video_utils import VideoProcessor
            processor = VideoProcessor()
            
            # Show video info
            try:
                video_info = processor.get_video_info(str(input_video))
                estimates = processor.estimate_processing_time(str(input_video), model)
                
                info_table = Table(title="Video Information")
                info_table.add_column("Property", style="cyan")
                info_table.add_column("Value", style="green")
                
                info_table.add_row("Duration", f"{video_info['duration']:.1f} seconds")
                info_table.add_row("Resolution", video_info['resolution'])
                info_table.add_row("FPS", f"{video_info['fps']:.1f}")
                info_table.add_row("Has Audio", "Yes" if video_info['has_audio'] else "No")
                info_table.add_row("Estimated Processing Time", f"{estimates['estimated_total']:.1f} seconds")
                
                console.print(info_table)
                
                # Ask for confirmation
                if not click.confirm("
Proceed with chapter generation?"):
                    console.print("[yellow]Operation cancelled.[/yellow]")
                    return
                    
            except Exception as e:
                console.print(f"[red]Error getting video info: {e}[/red]")
                if not click.confirm("Continue anyway?"):
                    return
        
        # Generate chapters
        console.print("
[blue]Starting chapter generation...[/blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            
            # Initialize generator
            task = progress.add_task("Initializing...", total=100)
            
            from src.chapter_generator import VideoChapterGenerator
            generator = VideoChapterGenerator(config)
            progress.update(task, advance=10, description="Generator initialized")
            
            # Generate chapters
            progress.update(task, description="Extracting audio...")
            progress.update(task, advance=20)
            
            progress.update(task, description="Transcribing audio...")
            progress.update(task, advance=30)
            
            progress.update(task, description="Analyzing content...")
            progress.update(task, advance=25)
            
            progress.update(task, description="Generating chapters...")
            chapters = generator.generate_chapters(str(input_video))
            progress.update(task, advance=15, description="Chapter generation complete")
            
        # Show results
        if chapters:
            console.print(f"
[green]Successfully generated {len(chapters)} chapters![/green]")
            
            # Show chapter preview
            preview_text = generator.export_chapters(chapters, 'preview')
            console.print("
[bold]Chapter Preview:[/bold]")
            console.print(Panel(preview_text, style="dim"))
            
            # Export chapters
            if all_formats:
                formats = ['youtube', 'srt', 'vtt', 'csv', 'json']
                console.print("
[blue]Exporting all formats...[/blue]")
                
                exported_files = {}
                for fmt in formats:
                    try:
                        output_path = generator.export_chapters(chapters, fmt)
                        exported_files[fmt] = output_path
                        console.print(f"  [green]✓[/green] {fmt.upper()}: {output_path}")
                    except Exception as e:
                        console.print(f"  [red]✗[/red] {fmt.upper()}: {e}")
                
            else:
                # Single format export
                try:
                    output_path = generator.export_chapters(chapters, output_format, output)
                    console.print(f"
[green]Exported to:[/green] {output_path}")
                except Exception as e:
                    console.print(f"[red]Export error: {e}[/red]")
                    sys.exit(1)
            
            # Show summary
            summary = generator.get_chapter_summary()
            
            summary_table = Table(title="Generation Summary")
            summary_table.add_column("Metric", style="cyan")
            summary_table.add_column("Value", style="green")
            
            summary_table.add_row("Total Chapters", str(summary['total_chapters']))
            summary_table.add_row("Average Duration", f"{summary['average_duration']:.1f}s")
            summary_table.add_row("Shortest Chapter", f"{summary['shortest_chapter']:.1f}s")
            summary_table.add_row("Longest Chapter", f"{summary['longest_chapter']:.1f}s")
            
            console.print(summary_table)
            
        else:
            console.print("[red]No chapters were generated. Check input file and try again.[/red]")
            sys.exit(1)
            
    except KeyboardInterrupt:
        console.print("
[yellow]Operation cancelled by user.[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        if verbose:
            import traceback
            console.print(traceback.format_exc())
        sys.exit(1)

@cli.command()
@click.argument('input_video', type=click.Path(exists=True, path_type=Path))
def info(input_video: Path):
    \"\"\"Show detailed information about a video file.\"\"\"
    
    try:
        from src.utils.video_utils import VideoProcessor
        
        console.print(Panel.fit(
            f"[bold blue]Video Information[/bold blue]
"
            f"[dim]{input_video.name}[/dim]",
            style="blue"
        ))
        
        processor = VideoProcessor()
        
        # Basic info
        video_info = processor.get_video_info(str(input_video))
        
        # Create info table
        info_table = Table(title="Video Properties")
        info_table.add_column("Property", style="cyan")
        info_table.add_column("Value", style="green")
        
        info_table.add_row("Filename", video_info['filename'])
        info_table.add_row("Duration", f"{video_info['duration']:.2f} seconds")
        info_table.add_row("Resolution", f"{video_info['width']}x{video_info['height']}")
        info_table.add_row("FPS", f"{video_info['fps']:.2f}")
        info_table.add_row("Aspect Ratio", f"{video_info['aspect_ratio']:.2f}")
        info_table.add_row("File Size", f"{video_info['file_size'] / (1024*1024):.1f} MB")
        info_table.add_row("Format", video_info['format'])
        info_table.add_row("Has Audio", "Yes" if video_info['has_audio'] else "No")
        
        console.print(info_table)
        
        # Processing estimates
        estimates_table = Table(title="Processing Estimates")
        estimates_table.add_column("Model Size", style="cyan")
        estimates_table.add_column("Processing Time", style="green")
        estimates_table.add_column("Speed", style="yellow")
        
        for model in ['tiny', 'base', 'small', 'medium', 'large']:
            estimates = processor.estimate_processing_time(str(input_video), model)
            estimates_table.add_row(
                model,
                f"{estimates['estimated_total']:.1f}s",
                estimates['processing_speed']
            )
        
        console.print(estimates_table)
        
        # Recommendations
        recommendations = processor.get_recommended_settings(str(input_video))
        
        rec_table = Table(title="Recommended Settings")
        rec_table.add_column("Setting", style="cyan")
        rec_table.add_column("Value", style="green")
        
        for key, value in recommendations.items():
            rec_table.add_row(key.replace('_', ' ').title(), str(value))
        
        console.print(rec_table)
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)

@cli.command()
def test():
    \"\"\"Test the installation and configuration.\"\"\"
    
    console.print(Panel.fit(
        "[bold blue]Video Chapter Generator - System Test[/bold blue]
"
        "[dim]Testing installation and dependencies[/dim]",
        style="blue"
    ))
    
    tests = []
    
    # Test imports
    try:
        import whisper
        tests.append(("OpenAI Whisper", "✓", "green"))
    except ImportError:
        tests.append(("OpenAI Whisper", "✗", "red"))
    
    try:
        import moviepy
        tests.append(("MoviePy", "✓", "green"))
    except ImportError:
        tests.append(("MoviePy", "✗", "red"))
    
    try:
        from sentence_transformers import SentenceTransformer
        tests.append(("Sentence Transformers", "✓", "green"))
    except ImportError:
        tests.append(("Sentence Transformers", "✗", "red"))
    
    try:
        import nltk
        tests.append(("NLTK", "✓", "green"))
    except ImportError:
        tests.append(("NLTK", "✗", "red"))
    
    # Test configuration
    try:
        from config.settings import get_config, validate_config
        config = get_config()
        if validate_config(config):
            tests.append(("Configuration", "✓", "green"))
        else:
            tests.append(("Configuration", "✗", "red"))
    except Exception:
        tests.append(("Configuration", "✗", "red"))
    
    # Test modules
    try:
        from src.chapter_generator import VideoChapterGenerator
        tests.append(("Chapter Generator", "✓", "green"))
    except ImportError:
        tests.append(("Chapter Generator", "✗", "red"))
    
    # Create test results table
    test_table = Table(title="System Test Results")
    test_table.add_column("Component", style="cyan")
    test_table.add_column("Status", style="bold")
    
    for component, status, style in tests:
        test_table.add_row(component, f"[{style}]{status}[/{style}]")
    
    console.print(test_table)
    
    # Overall status
    failed_tests = sum(1 for _, status, _ in tests if status == "✗")
    
    if failed_tests == 0:
        console.print("
[green]All tests passed! System is ready.[/green]")
    else:
        console.print(f"
[red]{failed_tests} test(s) failed. Please check installation.[/red]")
        sys.exit(1)

if __name__ == '__main__':
    cli()