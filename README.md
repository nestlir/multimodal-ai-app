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
