# Multimodal AI Application — Distributed AI Platform

> Microservices-based AI application combining text, voice and image processing with multiple model providers.

## Product overview

A proof-of-concept AI platform designed around independent processing services. A React client communicates with an API gateway, which routes requests to specialized services for text, voice, image and model-provider operations.

## Architecture

```text
React frontend
      │
API Gateway (Node.js)
      │
 ┌────┼───────────────┐
 ▼    ▼       ▼       ▼
Text Voice   Image    AI services
 │     │       │       │
 └─────┴───────┴───────┘
          Redis
```

The architecture separates concerns so individual workloads can evolve independently and be scaled without coupling the entire application.

## Capabilities

- text processing;
- speech-to-text and text-to-speech;
- image analysis and captioning;
- OpenAI and Anthropic provider integrations;
- WebSocket communication;
- Redis caching/session infrastructure;
- Docker Compose deployment;
- Kubernetes deployment configuration.

## Stack

**React · Node.js · Express · Python · Flask · Redis · Docker · Kubernetes · OpenAI · Anthropic · Transformers/BLIP**

## Local development

Prerequisites: Docker/Docker Compose, Node.js and Python. Copy `.env.example` to `.env` and configure provider keys as required.

```bash
docker-compose up -d
```

For service-by-service development, install dependencies in each service directory and start the gateway, processing services and frontend independently.

## Production direction

The architecture is intentionally suitable for further evolution: independent services, containerized deployment, centralized gateway routing and provider abstraction create clear extension points for additional models and workloads.

## Context

Presented as an architecture case study demonstrating distributed application design and AI integration patterns rather than as a simple API demo.
