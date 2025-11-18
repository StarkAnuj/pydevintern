# Vercel Deployment Guide

## Quick Deploy to Vercel

1. **Install Vercel CLI** (if not already installed):
   ```bash
   npm i -g vercel
   ```

2. **Deploy directly**:
   ```bash
   vercel
   ```

3. **Or deploy from GitHub**:
   - Push this repository to GitHub
   - Connect your GitHub repo to Vercel
   - Vercel will automatically deploy

## Project Structure for Vercel

```
pydevintern/
├── api/
│   ├── index.py          # Main Vercel serverless function
│   └── app.py           # Enhanced version with full UI
├── vercel.json          # Vercel configuration
├── requirements-vercel.txt  # Lightweight dependencies for Vercel
└── ... (other project files)
```

## Configuration Files

### vercel.json
- Configures Python runtime
- Sets up routing to API endpoints
- Defines function timeouts (5 minutes max)

### requirements-vercel.txt
- Minimal dependencies for fast deployment
- Flask for web framework
- Can be extended with lighter ML libraries

## Deployment Options

### Option 1: Basic Demo (Fastest)
- Uses `api/index.py` with mock responses
- Deploys in under 1 minute
- Perfect for showcasing UI and concept

### Option 2: Limited Processing
- Uses `api/app.py` with basic video processing
- May work for small files but limited by Vercel constraints
- 100MB file limit, 5-minute execution limit

### Option 3: Full Production
- Requires external storage (AWS S3, Google Cloud)
- Offload heavy processing to background jobs
- Use Vercel for UI + API orchestration

## Environment Variables

Set in Vercel dashboard if needed:
```
PROCESSING_MODE=demo  # or 'full'
MAX_FILE_SIZE=100     # MB
STORAGE_BACKEND=local # or 's3', 'gcs'
```

## Known Limitations on Vercel

1. **File Size**: 100MB limit for uploads
2. **Memory**: 1GB max for serverless functions
3. **Execution Time**: 5 minutes max
4. **Dependencies**: Large ML models may cause cold start issues

## Alternatives for Heavy Processing

If you need full video processing capabilities:

1. **Railway**: Better for longer-running processes
2. **Render**: Supports larger memory allocations
3. **Google Cloud Run**: Scalable container deployment
4. **AWS Lambda**: With larger memory configurations

## Commands to Deploy

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy from this directory
cd pydevintern
vercel

# Follow the prompts:
# - Link to existing project? [y/N] N
# - What's your project's name? video-chapter-generator
# - In which directory is your code located? ./
```

The deployment will:
1. Detect Python project
2. Install requirements-vercel.txt
3. Deploy the API endpoints
4. Provide you with a live URL

Your app will be live at: `https://your-project-name.vercel.app`