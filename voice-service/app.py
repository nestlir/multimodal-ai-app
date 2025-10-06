from flask import Flask, request, jsonify
from flask_cors import CORS
import speech_recognition as sr
from gtts import gTTS
import io
import base64
import tempfile
import os
from pydub import AudioSegment
import logging
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize speech recognizer
recognizer = sr.Recognizer()

@app.route('/speech-to-text', methods=['POST'])
def speech_to_text():
    try:
        data = request.get_json()
        if not data or 'audio' not in data:
            return jsonify({'error': 'Missing audio data in request'}), 400
            
        audio_data = data.get('audio')
        
        # Validate base64 data
        if not audio_data or not isinstance(audio_data, str):
            return jsonify({'error': 'Invalid audio data format'}), 400
        
        try:
            # Decode base64 audio
            audio_bytes = base64.b64decode(audio_data)
        except Exception as e:
            return jsonify({'error': 'Invalid base64 audio data'}), 400
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_file_path = tmp_file.name
        
        try:
            # Convert to text using Google Speech Recognition
            with sr.AudioFile(tmp_file_path) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source)
                audio = recognizer.record(source)
                text = recognizer.recognize_google(audio)
            
            logger.info(f"Successfully converted speech to text: {text[:50]}...")
            
            return jsonify({
                'status': 'success',
                'text': text,
                'confidence': 'high'  # Google doesn't return confidence scores
            })
            
        except sr.UnknownValueError:
            return jsonify({
                'status': 'error',
                'error': 'Could not understand audio'
            }), 400
        except sr.RequestError as e:
            return jsonify({
                'status': 'error',
                'error': f'Speech recognition service error: {str(e)}'
            }), 503
        
    except Exception as e:
        logger.error(f"Error in speech-to-text: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500
    finally:
        # Clean up temporary file
        if 'tmp_file_path' in locals() and os.path.exists(tmp_file_path):
            os.unlink(tmp_file_path)

@app.route('/text-to-speech', methods=['POST'])
def text_to_speech():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({'error': 'Missing text in request'}), 400
            
        text = data.get('text')
        language = data.get('language', 'en')
        
        if not text.strip():
            return jsonify({'error': 'Text cannot be empty'}), 400
        
        # Generate speech using gTTS
        tts = gTTS(text=text, lang=language, slow=False)
        
        # Save to bytes buffer
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        # Convert to base64
        audio_base64 = base64.b64encode(audio_buffer.read()).decode('utf-8')
        
        logger.info(f"Successfully converted text to speech: {text[:50]}...")
        
        return jsonify({
            'status': 'success',
            'audio': audio_base64,
            'format': 'mp3',
            'language': language,
            'text_length': len(text)
        })
        
    except Exception as e:
        logger.error(f"Error in text-to-speech: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/supported-languages', methods=['GET'])
def supported_languages():
    # Return supported languages for TTS
    languages = {
        'en': 'English',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh': 'Chinese'
    }
    return jsonify({'languages': languages})

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'voice-processing',
        'timestamp': datetime.utcnow().isoformat()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3002, debug=os.getenv('FLASK_DEBUG', False))