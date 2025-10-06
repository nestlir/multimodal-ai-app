const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');
const cors = require('cors');
const rateLimit = require('express-rate-limit');
const helmet = require('helmet');
const morgan = require('morgan');

const app = express();

// Security middleware
app.use(helmet());
app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

// Logging
app.use(morgan('combined'));

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 1000, // limit each IP to 1000 requests per windowMs
  message: 'Too many requests from this IP, please try again later.'
});
app.use('/api/', limiter);

// Service endpoints configuration
const services = {
  text: process.env.TEXT_SERVICE_URL || 'http://text-service:3001',
  voice: process.env.VOICE_SERVICE_URL || 'http://voice-service:3002',
  image: process.env.IMAGE_SERVICE_URL || 'http://image-service:3003',
  ai: process.env.AI_SERVICE_URL || 'http://ai-service:3004'
};

// Proxy middleware configuration
const createProxy = (target) => {
  return createProxyMiddleware({
    target,
    changeOrigin: true,
    pathRewrite: {
      '^/api/[^/]+': ''
    },
    onError: (err, req, res) => {
      console.error(`Proxy error for ${req.url}:`, err);
      res.status(503).json({ 
        error: 'Service temporarily unavailable',
        service: req.url.split('/')[2]
      });
    }
  });
};

// Route definitions
app.use('/api/text', createProxy(services.text));
app.use('/api/voice', createProxy(services.voice));
app.use('/api/image', createProxy(services.image));
app.use('/api/ai', createProxy(services.ai));

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ 
    status: 'healthy', 
    service: 'api-gateway',
    timestamp: new Date().toISOString(),
    uptime: process.uptime()
  });
});

// Root endpoint
app.get('/', (req, res) => {
  res.json({
    message: 'Multimodal AI API Gateway',
    version: '1.0.0',
    endpoints: {
      text: '/api/text',
      voice: '/api/voice', 
      image: '/api/image',
      ai: '/api/ai'
    }
  });
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error('Unhandled error:', err);
  res.status(500).json({ 
    error: 'Internal server error',
    message: process.env.NODE_ENV === 'development' ? err.message : 'Something went wrong'
  });
});

// 404 handler
app.use('*', (req, res) => {
  res.status(404).json({ error: 'Endpoint not found' });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`API Gateway running on port ${PORT}`);
  console.log(`Environment: ${process.env.NODE_ENV || 'development'}`);
});