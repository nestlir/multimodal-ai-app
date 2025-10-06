from flask import Flask, request, jsonify
from flask_cors import CORS
import redis
import json
from datetime import datetime
import uuid
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Redis configuration
redis_host = os.getenv('REDIS_HOST', 'localhost')
redis_port = int(os.getenv('REDIS_PORT', 6379))
redis_client = redis.Redis(host=redis_host, port=redis_port, decode_responses=True)

@app.route('/process', methods=['POST'])
def process_text():
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({'error': 'Missing text in request'}), 400
            
        text = data.get('text')
        user_id = data.get('user_id', 'anonymous')
        session_id = data.get('session_id', str(uuid.uuid4()))
        
        # Validate input
        if not text.strip():
            return jsonify({'error': 'Text cannot be empty'}), 400
        
        # Create message object
        message = {
            'id': str(uuid.uuid4()),
            'type': 'text',
            'content': text,
            'user_id': user_id,
            'session_id': session_id,
            'timestamp': datetime.utcnow().isoformat(),
            'status': 'received'
        }
        
        # Store in Redis for processing
        redis_client.publish('ai_processing_queue', json.dumps(message))
        
        # Store in session history
        session_key = f"session:{session_id}"
        redis_client.rpush(session_key, json.dumps(message))
        redis_client.expire(session_key, 3600)  # 1 hour expiry
        
        return jsonify({
            'status': 'success',
            'message_id': message['id'],
            'session_id': session_id,
            'message': 'Text received and queued for processing'
        }), 202
        
    except Exception as e:
        app.logger.error(f"Error processing text: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/history/<session_id>', methods=['GET'])
def get_history(session_id):
    try:
        session_key = f"session:{session_id}"
        messages = redis_client.lrange(session_key, 0, -1)
        history = [json.loads(msg) for msg in messages]
        
        return jsonify({
            'session_id': session_id,
            'message_count': len(history),
            'messages': history
        })
        
    except Exception as e:
        app.logger.error(f"Error retrieving history: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/sessions/<user_id>', methods=['GET'])
def get_user_sessions(user_id):
    try:
        # This is a simplified implementation
        # In production, you'd want a more robust session management
        return jsonify({
            'user_id': user_id,
            'sessions': []
        })
    except Exception as e:
        app.logger.error(f"Error retrieving user sessions: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    try:
        # Test Redis connection
        redis_client.ping()
        redis_status = 'connected'
    except:
        redis_status = 'disconnected'
        
    return jsonify({
        'status': 'healthy',
        'service': 'text-processing',
        'timestamp': datetime.utcnow().isoformat(),
        'redis': redis_status
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=3001, debug=os.getenv('FLASK_DEBUG', False))