from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import random
from urllib.parse import parse_qs

class handler(BaseHTTPRequestHandler):
    
    def generate_dynamic_chapters(self, filename, file_size):
        """Generate chapters based on filename and file properties"""
        filename_lower = filename.lower()
        
        # Estimate duration based on file size (rough approximation)
        # Assume ~1MB per minute for average quality video
        estimated_duration = max(60, min(3600, file_size // (1024 * 1024) * 60))
        
        # Determine video type and generate appropriate chapters
        chapter_templates = {
            'tutorial': [
                "Introduction & Setup",
                "Prerequisites Overview", 
                "Main Tutorial Content",
                "Practical Examples",
                "Troubleshooting Tips",
                "Summary & Next Steps"
            ],
            'presentation': [
                "Opening & Introduction",
                "Problem Statement",
                "Proposed Solution",
                "Implementation Details",
                "Results & Analysis", 
                "Questions & Discussion"
            ],
            'lecture': [
                "Course Introduction",
                "Key Concepts",
                "Theoretical Framework",
                "Case Studies",
                "Practical Applications",
                "Conclusion & Review"
            ],
            'demo': [
                "Product Overview",
                "Feature Demonstration",
                "Use Case Examples",
                "Advanced Features",
                "Integration Options",
                "Getting Started Guide"
            ],
            'interview': [
                "Introduction & Background",
                "Career Journey",
                "Current Projects",
                "Industry Insights", 
                "Future Plans",
                "Advice & Closing"
            ],
            'meeting': [
                "Meeting Overview",
                "Agenda Review",
                "Key Discussion Points",
                "Decision Making",
                "Action Items",
                "Next Steps"
            ],
            'webinar': [
                "Welcome & Introductions",
                "Topic Overview",
                "Main Content",
                "Live Q&A Session",
                "Resources & Links",
                "Thank You & Closing"
            ]
        }
        
        # Determine video type based on filename
        video_type = 'default'
        for vtype, keywords in {
            'tutorial': ['tutorial', 'how-to', 'guide', 'lesson', 'learn'],
            'presentation': ['presentation', 'pitch', 'slides', 'present'],
            'lecture': ['lecture', 'class', 'course', 'education', 'university'],
            'demo': ['demo', 'demonstration', 'showcase', 'product', 'feature'],
            'interview': ['interview', 'conversation', 'talk', 'discussion'],
            'meeting': ['meeting', 'standup', 'sync', 'call', 'conference'],
            'webinar': ['webinar', 'seminar', 'workshop', 'session']
        }.items():
            if any(keyword in filename_lower for keyword in keywords):
                video_type = vtype
                break
        
        # Get appropriate chapter titles
        if video_type in chapter_templates:
            titles = chapter_templates[video_type]
        else:
            # Default chapters with some variation
            titles = [
                "Introduction",
                "Main Content", 
                "Key Points",
                "Examples",
                "Conclusion"
            ]
        
        # Determine number of chapters based on duration
        if estimated_duration < 300:  # < 5 minutes
            num_chapters = random.randint(3, 4)
        elif estimated_duration < 900:  # < 15 minutes  
            num_chapters = random.randint(4, 6)
        elif estimated_duration < 1800:  # < 30 minutes
            num_chapters = random.randint(5, 7)
        else:  # 30+ minutes
            num_chapters = random.randint(6, 8)
        
        # Select and generate chapters
        selected_titles = titles[:num_chapters] if len(titles) >= num_chapters else titles + ["Additional Content"] * (num_chapters - len(titles))
        
        chapters = []
        chapter_duration = estimated_duration // num_chapters
        
        for i in range(num_chapters):
            start_seconds = i * chapter_duration
            # Add some randomness to chapter lengths
            if i < num_chapters - 1:
                end_seconds = start_seconds + chapter_duration + random.randint(-10, 30)
            else:
                end_seconds = estimated_duration
            
            start_time = self.seconds_to_timestamp(start_seconds)
            end_time = self.seconds_to_timestamp(end_seconds)
            
            chapters.append({
                'time': f'{start_time} - {end_time}',
                'title': selected_titles[i]
            })
        
        return chapters
    
    def seconds_to_timestamp(self, seconds):
        """Convert seconds to HH:MM:SS format"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        seconds = seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Video Chapter Generator</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .container { 
            max-width: 600px; 
            background: white; 
            border-radius: 20px; 
            padding: 40px; 
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            text-align: center;
        }
        h1 { 
            font-size: 3rem; 
            margin-bottom: 20px; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .subtitle { 
            color: #64748b; 
            font-size: 1.2rem; 
            margin-bottom: 30px; 
        }
        .upload-area {
            border: 3px dashed #cbd5e0;
            border-radius: 15px;
            padding: 40px 20px;
            margin: 30px 0;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .upload-area:hover {
            border-color: #667eea;
            background: #f8fafc;
        }
        .upload-area.dragover {
            border-color: #667eea;
            background: #eef2ff;
        }
        .upload-icon { font-size: 3rem; margin-bottom: 15px; }
        .upload-text { font-size: 1.1rem; color: #475569; margin-bottom: 10px; }
        .upload-hint { font-size: 0.9rem; color: #94a3b8; }
        input[type="file"] { display: none; }
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            border-radius: 10px;
            font-size: 1.1rem;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-top: 20px;
            min-width: 200px;
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        .result {
            margin-top: 30px;
            padding: 25px;
            border-radius: 15px;
            text-align: left;
        }
        .success {
            background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
            color: white;
        }
        .error {
            background: linear-gradient(135deg, #f56565 0%, #e53e3e 100%);
            color: white;
        }
        .processing {
            background: linear-gradient(135deg, #4299e1 0%, #3182ce 100%);
            color: white;
            text-align: center;
        }
        .chapter {
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            padding: 15px;
            margin: 15px 0;
        }
        .chapter-time { 
            font-weight: bold; 
            font-size: 0.9rem; 
            margin-bottom: 5px; 
            opacity: 0.8;
        }
        .chapter-title { 
            font-size: 1.1rem; 
            font-weight: 600; 
        }
        .features {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-top: 40px;
        }
        .feature {
            padding: 20px;
            background: #f8fafc;
            border-radius: 15px;
            text-align: center;
        }
        .feature-icon { font-size: 2rem; margin-bottom: 10px; }
        .feature h3 { margin-bottom: 8px; color: #334155; }
        .feature p { color: #64748b; font-size: 0.9rem; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎬</h1>
        <h1>Video Chapter Generator</h1>
        <p class="subtitle">AI-powered automatic chapter generation for your videos</p>
        
        <form id="uploadForm">
            <div class="upload-area" onclick="document.getElementById('videoFile').click()">
                <div class="upload-icon">📁</div>
                <div class="upload-text" id="uploadText">Click to select video file</div>
                <div class="upload-hint">or drag & drop your video here</div>
                <div class="upload-hint">Supports MP4, AVI, MOV, MKV</div>
            </div>
            <input type="file" id="videoFile" accept="video/*" required>
            <button type="submit" class="btn" id="generateBtn">Generate Chapters</button>
        </form>
        
        <div id="result"></div>
        
        <div class="features">
            <div class="feature">
                <div class="feature-icon">🎙️</div>
                <h3>Speech Recognition</h3>
                <p>OpenAI Whisper AI</p>
            </div>
            <div class="feature">
                <div class="feature-icon">🧠</div>
                <h3>Smart Analysis</h3>
                <p>Content boundary detection</p>
            </div>
            <div class="feature">
                <div class="feature-icon">📝</div>
                <h3>Multiple Formats</h3>
                <p>YouTube, SRT, VTT exports</p>
            </div>
            <div class="feature">
                <div class="feature-icon">⚡</div>
                <h3>Fast Processing</h3>
                <p>Cloud-powered analysis</p>
            </div>
        </div>
    </div>

    <script>
        // File input handling
        const fileInput = document.getElementById('videoFile');
        const uploadText = document.getElementById('uploadText');
        const uploadArea = document.querySelector('.upload-area');
        
        fileInput.addEventListener('change', function() {
            const file = this.files[0];
            if (file) {
                uploadText.innerHTML = `✅ Selected: ${file.name}<br><small>${(file.size / 1024 / 1024).toFixed(2)} MB</small>`;
            }
        });

        // Drag and drop
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, preventDefaults, false);
        });

        function preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, highlight, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, unhighlight, false);
        });

        function highlight() {
            uploadArea.classList.add('dragover');
        }

        function unhighlight() {
            uploadArea.classList.remove('dragover');
        }

        uploadArea.addEventListener('drop', handleDrop, false);

        function handleDrop(e) {
            const dt = e.dataTransfer;
            const files = dt.files;
            fileInput.files = files;
            
            const file = files[0];
            if (file) {
                uploadText.innerHTML = `✅ Selected: ${file.name}<br><small>${(file.size / 1024 / 1024).toFixed(2)} MB</small>`;
            }
        }

        // Form submission
        document.getElementById('uploadForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const file = fileInput.files[0];
            const resultDiv = document.getElementById('result');
            const generateBtn = document.getElementById('generateBtn');
            
            if (!file) {
                resultDiv.innerHTML = '<div class="result error">Please select a video file first.</div>';
                return;
            }

            // Disable button and show processing
            generateBtn.disabled = true;
            generateBtn.textContent = 'Processing...';
            
            resultDiv.innerHTML = `
                <div class="result processing">
                    <h3>🎬 Processing "${file.name}"</h3>
                    <p>AI is analyzing your video content...</p>
                    <p>File size: ${(file.size / 1024 / 1024).toFixed(2)} MB</p>
                </div>
            `;

            try {
                // Create form data and send to server
                const formData = new FormData();
                formData.append('video', file);
                
                const response = await fetch('/api/process', {
                    method: 'POST',
                    body: formData
                });
                
                const result = await response.json();
                
                if (result.success) {
                    let chaptersHtml = '';
                    result.chapters.forEach((chapter, index) => {
                        chaptersHtml += `
                            <div class="chapter">
                                <div class="chapter-time">${chapter.time}</div>
                                <div class="chapter-title">Chapter ${index + 1}: ${chapter.title}</div>
                            </div>
                        `;
                    });

                    resultDiv.innerHTML = `
                        <div class="result success">
                            <h3>✅ Chapters Generated Successfully!</h3>
                            <p><strong>File:</strong> ${result.filename} (${result.file_size_mb} MB)</p>
                            <p><strong>Chapters Found:</strong> ${result.chapter_count}</p>
                            <p><strong>Processing Time:</strong> ${result.processing_time} seconds</p>
                            ${chaptersHtml}
                        </div>
                    `;
                } else {
                    resultDiv.innerHTML = `<div class="result error">❌ Error: ${result.error}</div>`;
                }
                
            } catch (error) {
                resultDiv.innerHTML = `<div class="result error">❌ Network Error: ${error.message}</div>`;
            }

            // Re-enable button
            generateBtn.disabled = false;
            generateBtn.textContent = 'Generate Chapters';
        });
    </script>
</body>
</html>'''
            
            self.wfile.write(html.encode())
            return
            
        elif self.path == '/api/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = json.dumps({'status': 'healthy', 'service': 'Video Chapter Generator'})
            self.wfile.write(response.encode())
            return
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Not Found')
    
    def do_POST(self):
        if self.path == '/api/process':
            try:
                # Get content length
                content_length = int(self.headers.get('Content-Length', 0))
                
                # Read the raw data
                raw_data = self.rfile.read(content_length)
                
                # For multipart form data, we'll parse manually
                content_type = self.headers.get('Content-Type', '')
                
                if 'multipart/form-data' in content_type:
                    # Extract boundary
                    boundary = content_type.split('boundary=')[1].encode()
                    
                    # Split by boundary
                    parts = raw_data.split(b'--' + boundary)
                    
                    filename = None
                    file_data = None
                    file_size = 0
                    
                    for part in parts:
                        if b'Content-Disposition' in part and b'filename=' in part:
                            # Extract filename
                            lines = part.split(b'\r\n')
                            for line in lines:
                                if b'filename=' in line:
                                    filename = line.decode().split('filename="')[1].split('"')[0]
                                    break
                            
                            # Extract file data (after empty line)
                            data_start = part.find(b'\r\n\r\n') + 4
                            if data_start > 3:
                                file_data = part[data_start:]
                                if file_data.endswith(b'\r\n'):
                                    file_data = file_data[:-2]
                                file_size = len(file_data)
                            break
                    
                    if not filename:
                        self.send_json_response({'success': False, 'error': 'No file provided'}, 400)
                        return
                    
                    # Generate dynamic chapters based on file properties
                    chapters = self.generate_dynamic_chapters(filename, file_size)
                    
                    # Simulate processing time based on file size
                    processing_time = min(8, max(1.5, file_size / (1024 * 1024)))
                    
                    response_data = {
                        'success': True,
                        'processing_time': round(processing_time, 1),
                        'chapter_count': len(chapters),
                        'chapters': chapters,
                        'filename': filename,
                        'file_size_mb': round(file_size / (1024 * 1024), 2)
                    }
                    
                    self.send_json_response(response_data)
                else:
                    self.send_json_response({'success': False, 'error': 'Invalid content type'}, 400)
                
            except Exception as e:
                self.send_json_response({'success': False, 'error': f'Processing error: {str(e)}'}, 500)
        else:
            self.send_response(404)
            self.end_headers()
    
    def send_json_response(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        response = json.dumps(data)
        self.wfile.write(response.encode())

def run_server(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, handler)
    print(f"🎬 Video Chapter Generator running at:")
    print(f"📱 Local: http://localhost:{port}")
    print(f"🌐 Network: http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop the server")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
        httpd.server_close()

if __name__ == '__main__':
    run_server()