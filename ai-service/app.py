from flask import Flask, request, jsonify
from flask_cors import CORS
import openai
import anthropic
import redis
import json
import os
import logging
from dotenv import load_dotenv
from datetime import datetime
import uuid

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Redis configuration
redis_host = os.getenv('REDIS_HOST', 'localhost')
redis_port = int(os.getenv('REDIS_PORT', 6379))
redis_client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

# Initialize AI clients
ai_clients = {}

def initialize_ai_clients():
    """Initialize AI provider clients"""
    try:
        # OpenAI
        openai_api_key = os.getenv('OPENAI_API_KEY')
        if openai_api_key:
            ai_clients['openai'] = {
                'client': openai.OpenAI(api_key=openai_api_key),
                'models': ['gpt-4', 'gpt-4-turbo-preview', 'gpt-3.5-turbo']
            }
            logger.info("OpenAI client initialized")
        
        # Anthropic
        anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
        if anthropic_api_key:
            ai_clients['anthropic'] = {
                'client': anthropic.Anthropic(api_key=anthropic_api_key),
                'models': ['claude-3-opus-20240229', 'claude-3-sonnet-20240229', 'claude-3-haiku-20240307']
            }
            logger.info("Anthropic client initialized")
            
    except Exception as e:
        logger.error(f"Error initializing AI clients: {str(e)}")

# Initialize clients on startup
initialize_ai_clients()

@app.route('/process', methods=['POST'])
def process_request():
    try:
        data = request.get_json()
        if not data or 'messages' not in data:
            return jsonify({'error': 'Missing messages in request'}), 400
            
        provider = data.get('provider', 'openai')
        messages = data.get('messages', [])
        modality = data.get('modality', 'text')
        model = data.get('model')
        
        # Validate provider
        if provider not in ai_clients:
            available_providers = list(ai_clients.keys())
            return jsonify({
                'error': f'Provider {provider} not available',
                'available_providers': available_providers
            }), 400
        
        # Process request based on modality
        if modality == 'text':
            response = process_text_request(messages, provider, model)
        elif modality == 'multimodal':
            response = process_multimodal_request(messages, provider, model)
        else:
            return jsonify({'error': f'Unsupported modality: {modality}'}), 400
        
        # Store response in Redis for history
        try:
            response_id = str(uuid.uuid4())
            response_data = {
                'id': response_id,
                'provider': provider,
                'model': model,
                'modality': modality,
                'timestamp': datetime.utcnow().isoformat(),
                'response': response
            }
            redis_client.setex(f"response:{response_id}", 3600, json.dumps(response_data))
        except Exception as e:
            logger.warning(f"Failed to cache response: {str(e)}")
        
        return jsonify({
            'status': 'success',
            'response': response,
            'provider': provider,
            'model': model,
            'response_id': response_id
        })
        
    except Exception as e:
        logger.error(f"Error processing AI request: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def process_text_request(messages, provider, model=None):
    """Process text-only requests"""
    if provider == 'openai':
        client = ai_clients['openai']['client']
        model = model or ai_clients['openai']['models'][0]
        
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=1000,
            temperature=0.7
        )
        return response.choices[0].message.content
    
    elif provider == 'anthropic':
        client = ai_clients['anthropic']['client']
        model = model or ai_clients['anthropic']['models'][0]
        
        # Convert message format for Anthropic
        system_message = None
        conversation_messages = []
        
        for msg in messages:
            if msg['role'] == 'system':
                system_message = msg['content']
            else:
                conversation_messages.append(msg)
        
        response = client.messages.create(
            model=model,
            messages=conversation_messages,
            system=system_message,
            max_tokens=1000,
            temperature=0.7
        )
        return response.content[0].text

def process_multimodal_request(messages, provider, model=None):
    """Process multimodal requests (text + images)"""
    # This is a simplified implementation
    # In production, you'd handle image URLs or base64 images in messages
    
    if provider == 'openai':
        # GPT-4 Vision can handle images
        client = ai_clients['openai']['client']
        model = model or 'gpt-4-vision-preview'
        
        # Convert messages to include image support
        formatted_messages = []
        for msg in messages:
            formatted_msg = {'role': msg['role']}
            
            # Check if content contains image references
            if isinstance(msg['content'], str) and 'image' in msg.lower():
                # This would need proper image URL/base64 handling
                formatted_msg['content'] = msg['content']
            else:
                formatted_msg['content'] = msg['content']
                
            formatted_messages.append(formatted_msg)
        
        response = client.chat.completions.create(
            model=model,
            messages=formatted_messages,
            max_tokens=1000
        )
        return response.choices[0].message.content
    
    else:
        # Fallback to text-only for providers without multimodal support
        logger.warning(f"Multimodal not supported for {provider}, falling back to text")
        return process_text_request(messages, provider, model)

@app.route('/providers', methods=['GET'])
def list_providers():
    """List available AI providers and their models"""
    providers_info = {}
    for provider, config in ai_clients.items():
        providers_info[provider] = {
            'models': config['models'],
            'status': 'available'
        }
    
    return jsonify({'providers': providers_info})

@app.route('/response/<response_id>', methods=['GET'])
def get_response(response_id):
    """Retrieve cached response by ID"""
    try:
        cached_data = redis_client.get(f"response:{response_id}")
        if not cached_data:
            return jsonify({'error': 'Response not found or expired'}), 404
        
        response_data = json.loads(cached_data)
        return jsonify(response_data)
    except Exception as e:
        logger.error(f"Error retrieving response: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    redis_status = 'connected'
    try:
        redis_client.ping()
    except:
        redis_status = 'disconnected'
    
    providers_status = {}
    for provider in ai_clients.keys():
        providers_status[provider] = 'available'
    
    return jsonify({
        'status': 'healthy',
        'service': 'ai-core',
        'timestamp': datetime.utcnow().isoformat(),
        'redis': redis_status,
        'providers': providers_status
    })

@app.route('/clients/reload', methods=['POST'])
def reload_clients():
    """Reload AI clients (useful for API key updates)"""
    try:
        initialize_ai_clients()
        return jsonify({
            'status': 'success', 
            'message': 'AI clients reloaded successfully',
            'available_providers': list(ai_clients.keys())
        })
    except Exception as e:
        return jsonify({'error': f'Failed to reload clients: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3004, debug=os.getenv('FLASK_DEBUG', False))