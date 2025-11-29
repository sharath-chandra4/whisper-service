#!/usr/bin/env python3
"""
Flask service for Whisper transcription
Separates the Whisper model from the main Next.js application
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import whisper
import os
import tempfile
import shutil
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for Next.js to call this service

# Load Whisper model on startup
WHISPER_MODEL = os.getenv('WHISPER_MODEL', 'base')
logger.info(f"Loading Whisper model: {WHISPER_MODEL}")
model = whisper.load_model(WHISPER_MODEL)
logger.info("Whisper model loaded successfully")


def check_ffmpeg():
    """Check if ffmpeg is available"""
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg not found in PATH. Please install FFmpeg."
        )


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model': WHISPER_MODEL
    })


@app.route('/transcribe', methods=['POST'])
def transcribe():
    """
    Transcribe audio/video file
    
    Expected form data:
    - file: The audio/video file
    - language: (optional) Language code
    - translate: (optional) Boolean to translate to English
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        # Get optional parameters
        language = request.form.get('language', None)
        translate = request.form.get('translate', 'false').lower() == 'true'
        
        # Check FFmpeg
        check_ffmpeg()
        
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.filename).suffix) as tmp_file:
            file.save(tmp_file.name)
            tmp_path = tmp_file.name
        
        try:
            logger.info(f"Transcribing file: {file.filename}, language: {language}, translate: {translate}")
            
            # Transcribe
            if translate:
                result = model.transcribe(
                    tmp_path,
                    task='translate',
                    language=language,
                    verbose=False,
                    word_timestamps=False
                )
            else:
                result = model.transcribe(
                    tmp_path,
                    language=language,
                    verbose=False,
                    word_timestamps=False
                )
            
            # Format segments
            segments = []
            for segment in result.get("segments", []):
                segments.append({
                    "start": segment["start"],
                    "end": segment["end"],
                    "text": segment["text"].strip()
                })
            
            response_data = {
                "text": result.get("text", ""),
                "language": result.get("language", "unknown"),
                "segments": segments,
                "duration": result.get("duration", 0)
            }
            
            logger.info(f"Transcription completed: {len(segments)} segments")
            return jsonify(response_data)
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}")
        return jsonify({
            'error': str(e),
            'type': type(e).__name__
        }), 500


@app.route('/transcribe-url', methods=['POST'])
def transcribe_url():
    """
    Transcribe from a URL
    
    Expected JSON:
    - url: URL to the audio/video file
    - language: (optional) Language code
    - translate: (optional) Boolean to translate to English
    """
    try:
        data = request.get_json()
        
        if not data or 'url' not in data:
            return jsonify({'error': 'No URL provided'}), 400
        
        url = data['url']
        language = data.get('language', None)
        translate = data.get('translate', False)
        
        # Check FFmpeg
        check_ffmpeg()
        
        logger.info(f"Transcribing from URL: {url}, language: {language}, translate: {translate}")
        
        # Transcribe directly from URL
        if translate:
            result = model.transcribe(
                url,
                task='translate',
                language=language,
                verbose=False,
                word_timestamps=False
            )
        else:
            result = model.transcribe(
                url,
                language=language,
                verbose=False,
                word_timestamps=False
            )
        
        # Format segments
        segments = []
        for segment in result.get("segments", []):
            segments.append({
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"].strip()
            })
        
        response_data = {
            "text": result.get("text", ""),
            "language": result.get("language", "unknown"),
            "segments": segments,
            "duration": result.get("duration", 0)
        }
        
        logger.info(f"Transcription completed: {len(segments)} segments")
        return jsonify(response_data)
    
    except Exception as e:
        logger.error(f"Transcription error: {str(e)}")
        return jsonify({
            'error': str(e),
            'type': type(e).__name__
        }), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
