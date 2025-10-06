#!/bin/bash

set -e

echo "Starting Multimodal AI Application Deployment..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Load environment variables
if [ -f .env ]; then
    echo "Loading environment variables from .env file..."
    export $(cat .env | grep -v '^#' | xargs)
else
    echo "Warning: .env file not found. Using default values."
fi

# Build and tag Docker images
echo "Building Docker images..."

# API Gateway
echo "Building API Gateway..."
docker build -t multimodal-ai/api-gateway:latest ./api-gateway

# Text Service
echo "Building Text Service..."
docker build -t multimodal-ai/text-service:latest ./text-service

# Voice Service  
echo "Building Voice Service..."
docker build -t multimodal-ai/voice-service:latest ./voice-service

# Image Service
echo "Building Image Service..."
docker build -t multimodal-ai/image-service:latest ./image-service

# AI Service
echo "Building AI Service..."
docker build -t multimodal-ai/ai-service:latest ./ai-service

# Frontend
echo "Building Frontend..."
docker build -t multimodal-ai/frontend:latest ./frontend

# Start services with Docker Compose
echo "Starting services with Docker Compose..."
docker-compose up -d

# Wait for services to be healthy
echo "Waiting for services to be ready..."
sleep 30

# Check service health
echo "Checking service health..."
curl -f http://localhost:3000/health || echo "API Gateway health check failed"
curl -f http://localhost:3001/health || echo "Text Service health check failed" 
curl -f http://localhost:3002/health || echo "Voice Service health check failed"
curl -f http://localhost:3003/health || echo "Image Service health check failed"
curl -f http://localhost:3004/health || echo "AI Service health check failed"

echo "Deployment completed successfully!"
echo ""
echo "Access the application at:"
echo "  Frontend: http://localhost:3005"
echo "  API Gateway: http://localhost:3000"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop services: docker-compose down"