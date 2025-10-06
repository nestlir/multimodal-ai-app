# Development Guide

## Local Development Setup

### Prerequisites
- Node.js 16+
- Python 3.9+
- Redis
- Docker (optional)

### Running Services Manually

1. **Start Redis**
```bash
docker run -d -p 6379:6379 redis:alpine
# or
redis-server