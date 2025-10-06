from flask import Flask, request, jsonify
from flask_cors import CORS
import base64
from PIL import Image
import io
import logging
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variable for model (loaded on first use)
model = None
processor = None

def load_models():
    """Lazy loading of ML models"""
    global model, processor
    if model is None or processor is None:
        try:
            from transformers import BlipProcessor, BlipForConditionalGeneration
            import torch
            
            logger.info("Loading BLIP model...")
            processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
            model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
            
            # Use GPU if available
            if torch.cuda.is_available():
                model = model.cuda()
                logger.info("Using GPU for image processing")
            else:
                logger.info("Using CPU for image processing")
                
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            raise

@app.route('/analyze', methods=['POST'])
def analyze_image():
    try:
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'Missing image data in request'}), 400
            
        image_data = data.get('image')
        
        # Validate base64 data
        if not image_data or not isinstance(image_data, str):
            return jsonify({'error': 'Invalid image data format'}), 400
        
        try:
            # Decode base64 image
            image_bytes = base64.b64decode(image_data)
            image = Image.open(io.BytesIO(image_bytes))
        except Exception as e:
            return jsonify({'error': 'Invalid base64 image data'}), 400
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Load models if not already loaded
        load_models()
        
        # Generate caption
        inputs = processor(image, return_tensors="pt")
        
        # Move to GPU if available
        if hasattr(model, 'device'):
            inputs = {k: v.to(model.device) for k, v in inputs.items()}
        
        out = model.generate(**inputs, max_length=50, num_beams=5)
        caption = processor.decode(out[0], skip_special_tokens=True)
        
        # Extract image metadata
        metadata = {
            'width': image.width,
            'height': image.height,
            'format': image.format,
            'mode': image.mode,
            'size_bytes': len(image_bytes)
        }
        
        logger.info(f"Successfully analyzed image: {caption}")
        
        return jsonify({
            'status': 'success',
            'caption': caption,
            'metadata': metadata
        })
        
    except Exception as e:
        logger.error(f"Error analyzing image: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/extract-text', methods=['POST'])
def extract_text():
    try:
        # Placeholder for OCR functionality
        # In production, you would use:
        # pytesseract or easyocr for text extraction
        
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'Missing image data in request'}), 400
            
        return jsonify({
            'status': 'success',
            'text': 'OCR functionality not implemented in this version',
            'note': 'Install pytesseract or easyocr for text extraction'
        })
        
    except Exception as e:
        logger.error(f"Error extracting text: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    model_status = 'loaded' if model is not None else 'not loaded'
    return jsonify({
        'status': 'healthy',
        'service': 'image-processing',
        'timestamp': datetime.utcnow().isoformat(),
        'model_status': model_status
    })

@app.route('/models/reload', methods=['POST'])
def reload_models():
    """Endpoint to reload models (useful for updates)"""
    global model, processor
    try:
        model = None
        processor = None
        load_models()
        return jsonify({'status': 'success', 'message': 'Models reloaded successfully'})
    except Exception as e:
        return jsonify({'error': f'Failed to reload models: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3003, debug=os.getenv('FLASK_DEBUG', False))