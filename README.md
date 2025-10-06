# Multimodal AI Application

A scalable multimodal AI application with microservices architecture supporting text, voice, and image processing.

## Features

- **Text Processing**: Natural language understanding and generation
- **Voice Processing**: Speech-to-text and text-to-speech
- **Image Processing**: Image analysis and captioning
- **Multiple AI Providers**: OpenAI GPT-4 and Anthropic Claude
- **Real-time Communication**: WebSocket support
- **Scalable Architecture**: Microservices with Kubernetes support

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 16+ (for development)
- Python 3.8+ (for development)

### Local Development

1. Clone the repository:
```bash
git clone <repository-url>
cd multimodal-ai-app

cp .env.example .env
# Edit .env with your API keys

docker-compose up -d# multimodal-ai-app


# Multimodal AI Application

A scalable multimodal AI application with microservices architecture supporting text, voice, and image processing.

## 🚀 Features

- **Text Processing**: Natural language understanding and generation
- **Voice Processing**: Speech-to-text and text-to-speech conversion
- **Image Processing**: Image analysis and captioning using BLIP model
- **Multiple AI Providers**: OpenAI GPT-4 and Anthropic Claude integration
- **Microservices Architecture**: Independent scalable services
- **Docker & Kubernetes**: Containerized deployment
- **Real-time Communication**: WebSocket support
- **Redis Caching**: Session management and message queue

## 🏗️ Architecture
┌─────────────────┐ ┌──────────────────┐
│ Frontend │ │ API Gateway │
│ (React) │◄──►│ (Node.js) │
└─────────────────┘ └──────────────────┘
│
┌──────────────┬────────┼────────┬──────────────┐
│ │ │ │ │
┌─────▼─────┐ ┌─────▼─────┐ │ ┌─────▼─────┐ ┌─────▼─────┐
│ Text │ │ Voice │ │ │ Image │ │ AI │
│ Service │ │ Service │ │ │ Service │ │ Service │
│ (Python) │ │ (Python) │ │ │ (Python) │ │ (Python) │
└───────────┘ └───────────┘ │ └───────────┘ └───────────┘
│
┌─────▼─────┐
│ Redis │
│ (Cache & │
│ Queue) │
└───────────┘


## 🛠️ Tech Stack

### Backend Services
- **API Gateway**: Node.js, Express
- **Text Service**: Python, Flask, Redis
- **Voice Service**: Python, SpeechRecognition, gTTS
- **Image Service**: Python, Transformers, BLIP model
- **AI Service**: Python, OpenAI, Anthropic

### Frontend
- **React** with modern hooks
- **Axios** for API communication
- **Responsive CSS** design

### Infrastructure
- **Docker & Docker Compose**
- **Redis** for caching and sessions
- **Nginx** for reverse proxy (frontend)

## 📦 Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API key (optional)
- Anthropic API key (optional)

### Local Development

1. **Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/multimodal-ai-app.git
cd multimodal-ai-app

cp .env.example .env
# Edit .env with your API keys

docker-compose up -d

Access the application

Frontend: http://localhost:3005

API Gateway: http://localhost:3000

🔧 API Endpoints
Service	Endpoint	Description
Text	POST /api/text/process	Process text messages
Voice	POST /api/voice/speech-to-text	Convert speech to text
Image	POST /api/image/analyze	Analyze and caption images
AI	POST /api/ai/process	Process with AI models

🚀 Deployment
Production with Docker Compose
bash
docker-compose -f docker-compose.prod.yml up -d
Kubernetes
bash
kubectl apply -f k8s/
📁 Project Structure
text
multimodal-ai-app/
├── api-gateway/          # API Gateway service
├── text-service/         # Text processing service
├── voice-service/        # Voice processing service
├── image-service/        # Image processing service
├── ai-service/          # Core AI integration service
├── frontend/            # React frontend application
├── k8s/                 # Kubernetes deployment files
├── scripts/             # Deployment and utility scripts
└── docker-compose.yml   # Main docker compose file


# Terminal 1 - API Gateway
cd api-gateway && npm install && npm run dev

# Terminal 2 - Text Service  
cd text-service && pip install -r requirements.txt && python app.py

# Terminal 3 - Voice Service
cd voice-service && pip install -r requirements.txt && python app.py

# Terminal 4 - Image Service
cd image-service && pip install -r requirements.txt && python app.py

# Terminal 5 - AI Service
cd ai-service && pip install -r requirements.txt && python app.py

cd frontend && npm install && npm start

Environment Variables
Copy .env.example to .env and configure:

OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
REDIS_HOST=localhost

Testing

# Backend tests
cd text-service && python -m pytest

# Frontend tests  
cd frontend && npm test
