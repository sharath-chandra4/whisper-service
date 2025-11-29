# Whisper Transcription Service

A standalone Flask service for audio/video transcription using OpenAI's Whisper model.

## Features

- Transcribe audio/video files
- Support for multiple languages
- Translation to English
- RESTful API
- Docker support for easy deployment

## Prerequisites

- Python 3.10+
- FFmpeg
- pip

## Installation

### Local Development

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Make sure FFmpeg is installed:
```bash
# Windows (using Chocolatey)
choco install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt-get install ffmpeg
```

3. Run the service:
```bash
python app.py
```

The service will start on `http://localhost:5000`

### Docker Deployment

1. Build the Docker image:
```bash
docker build -t whisper-service .
```

2. Run the container:
```bash
docker run -p 5000:5000 -e WHISPER_MODEL=base whisper-service
```

## Environment Variables

- `WHISPER_MODEL`: Whisper model to use (tiny, base, small, medium, large). Default: `base`
- `PORT`: Port to run the service on. Default: `5000`

## API Endpoints

### Health Check
```
GET /health
```

Response:
```json
{
  "status": "healthy",
  "model": "base"
}
```

### Transcribe File
```
POST /transcribe
Content-Type: multipart/form-data
```

Form Data:
- `file`: Audio/video file
- `language` (optional): Language code (e.g., 'en', 'es', 'fr')
- `translate` (optional): 'true' to translate to English

Response:
```json
{
  "text": "Full transcription text",
  "language": "en",
  "segments": [
    {
      "start": 0.0,
      "end": 5.5,
      "text": "Hello world"
    }
  ],
  "duration": 120.5
}
```

### Transcribe from URL
```
POST /transcribe-url
Content-Type: application/json
```

JSON Body:
```json
{
  "url": "https://example.com/video.mp4",
  "language": "en",
  "translate": false
}
```

Response: Same as `/transcribe`

## Usage Examples

### Using curl

```bash
# Transcribe a file
curl -X POST http://localhost:5000/transcribe \
  -F "file=@video.mp4" \
  -F "language=en"

# Transcribe from URL
curl -X POST http://localhost:5000/transcribe-url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/video.mp4", "language": "en"}'
```

### Using Python

```python
import requests

# Transcribe a file
with open('video.mp4', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/transcribe',
        files={'file': f},
        data={'language': 'en'}
    )
    result = response.json()
    print(result['text'])
```

## Deployment

### Render.com

1. Create a new Web Service
2. Connect your repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `python app.py`
5. Add environment variable: `WHISPER_MODEL=base`

### Railway.app

1. Create a new project
2. Deploy from GitHub
3. Railway will auto-detect the Dockerfile
4. Add environment variable: `WHISPER_MODEL=base`

### Heroku

1. Create a new app
2. Add Python buildpack
3. Deploy using Git or GitHub integration
4. Set config var: `WHISPER_MODEL=base`

## Performance Notes

- **tiny**: Fastest, least accurate (~1GB RAM)
- **base**: Good balance (~1GB RAM) - **Recommended**
- **small**: Better accuracy (~2GB RAM)
- **medium**: High accuracy (~5GB RAM)
- **large**: Best accuracy (~10GB RAM)

Choose the model based on your deployment resources and accuracy requirements.

## Troubleshooting

### FFmpeg not found
Make sure FFmpeg is installed and in your PATH.

### Out of memory
Try using a smaller model (tiny or base) or increase your deployment resources.

### Slow transcription
Consider using a smaller model or deploying on a machine with GPU support.
