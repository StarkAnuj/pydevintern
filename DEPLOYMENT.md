# Video Chapter Generator - Deployment Guide

## 📦 Quick Deployment Options

### 1. Local Development Setup
```bash
# Clone the repository
git clone <repository-url>
cd video-chapter-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-prod.txt

# Run the application
python main.py --demo
```

### 2. Docker Deployment (Recommended)
```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build manually
docker build -t video-chapters .
docker run -p 5000:5000 -v $(pwd)/data:/app/data video-chapters
```

### 3. Production Web Server
```bash
# Install with web dependencies
pip install -r requirements-prod.txt gunicorn

# Run with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 web_interface:app

# Or with Docker for production
docker-compose --profile production up
```

## 🚀 Cloud Platform Deployment

### AWS EC2
1. Launch Ubuntu 20.04+ instance
2. Install Docker: `sudo apt update && sudo apt install docker.io docker-compose`
3. Clone repository and run: `docker-compose up -d`
4. Configure security group: Allow port 5000 (or 80 with nginx)

### Google Cloud Platform
```bash
# Deploy to Cloud Run
gcloud builds submit --tag gcr.io/PROJECT-ID/video-chapters
gcloud run deploy --image gcr.io/PROJECT-ID/video-chapters --platform managed
```

### Azure Container Instances
```bash
# Create resource group and deploy
az group create --name video-chapters --location eastus
az container create --resource-group video-chapters --name video-chapters \
  --image your-registry/video-chapters --cpu 2 --memory 8 --ports 5000
```

### Heroku
```bash
# Install Heroku CLI and login
heroku create your-app-name
heroku container:push web
heroku container:release web
```

## ⚙️ Configuration Options

### Environment Variables
```env
# Optional configuration
WHISPER_MODEL=base          # Model size: tiny, base, small, medium, large
FLASK_ENV=production        # Environment mode
MAX_FILE_SIZE=500MB         # Upload limit
CACHE_DIR=/app/cache        # Cache directory
OUTPUT_DIR=/app/output      # Output directory
```

### Advanced Configuration
Edit `config/settings.py` for:
- Custom AI model settings
- Processing parameters  
- Output format preferences
- Performance tuning

## 🔧 System Requirements

### Minimum Requirements
- **CPU**: 2 cores
- **RAM**: 4GB
- **Storage**: 10GB
- **Python**: 3.8+

### Recommended for Production
- **CPU**: 4+ cores
- **RAM**: 8GB+
- **Storage**: 50GB+ SSD
- **Python**: 3.11+

### GPU Acceleration (Optional)
For faster processing with large videos:
- NVIDIA GPU with CUDA support
- Install: `pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118`

## 📊 Performance Tuning

### Processing Speed
- Use `tiny` or `base` Whisper models for faster processing
- Enable GPU acceleration for large files
- Adjust `chunk_length` in configuration for memory optimization

### Memory Management
- Monitor RAM usage during processing
- Use smaller batch sizes for content analysis
- Clear cache regularly: `rm -rf cache/*`

## 🔐 Security Considerations

### Production Security
- Use HTTPS in production (configure nginx/load balancer)
- Set file upload limits
- Implement rate limiting
- Use environment variables for sensitive configuration
- Regular security updates: `pip install --upgrade -r requirements-prod.txt`

### File Security
- Validate uploaded file types
- Scan for malware (optional)
- Automatic cleanup of temporary files
- Secure file storage permissions

## 📈 Monitoring & Logging

### Application Logs
- Logs saved to `video_chapter_generator.log`
- Configure log rotation for production
- Monitor processing times and errors

### Health Checks
- HTTP endpoint: `/health` (when web interface is running)
- Docker health check included
- Monitor disk space and memory usage

## 🚨 Troubleshooting

### Common Issues
1. **FFmpeg not found**: Install system FFmpeg package
2. **Out of memory**: Reduce batch sizes or use smaller models
3. **Slow processing**: Use GPU acceleration or smaller models
4. **Port conflicts**: Change port in docker-compose.yml or web_interface.py

### Debug Mode
```bash
# Run with verbose logging
python main.py --verbose your_video.mp4

# Test system components
python main.py --test
```

## 📞 Support

For deployment issues:
1. Check the logs: `tail -f video_chapter_generator.log`
2. Verify system requirements
3. Test with demo: `python main.py --demo`
4. Check GitHub issues for common problems