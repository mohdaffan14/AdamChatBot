# AI Chatbot Backend API

This is the backend API service for the AI Chatbot that provides advanced features without changing the frontend UI.

## Features

1. **FastAPI Server** - High-performance API server
2. **API Key Management** - Dynamic API key configuration
3. **Large File Handling** - Support for 200-300MB file uploads
4. **Runtime Configuration** - Change settings anytime without restart
5. **CORS Support** - Secure communication with frontend

## API Endpoints

### Health Check
- `GET /` - API health check

### API Key Management
- `GET /api-keys/{service}` - Get masked API key for a service
- `POST /api-keys` - Update API key for a service

### File Handling
- `POST /upload-file` - Handle large file uploads (200-300MB)

### Configuration
- `GET /config/{setting}` - Get specific configuration setting
- `GET /config` - Get all configuration settings
- `POST /config` - Update configuration setting

### System Status
- `GET /status` - Get system status

## Usage

### Starting the Server
```bash
python start_backend.py
```

### API Key Management
```bash
# Get API key status
curl http://localhost:8000/api-keys/gemini

# Update API key
curl -X POST http://localhost:8000/api-keys \
  -H "Content-Type: application/json" \
  -d '{"service": "gemini", "key": "your-new-api-key"}'
```

### File Upload
```bash
# Upload large file
curl -X POST http://localhost:8000/upload-file \
  -F "file=@your-large-file.pdf" \
  -F "max_size_mb=300"
```

### Configuration Management
```bash
# Get configuration
curl http://localhost:8000/config/max_file_size_mb

# Update configuration
curl -X POST http://localhost:8000/config \
  -H "Content-Type: application/json" \
  -d '{"setting": "max_file_size_mb", "value": "250"}'
```

## Integration with Frontend

The backend API can be accessed from the Streamlit frontend using HTTP requests:

```python
import requests

# Update API key
response = requests.post('http://localhost:8000/api-keys', json={
    'service': 'gemini',
    'key': 'new-api-key'
})

# Upload file
with open('large_file.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/upload-file', files=files)
```

## Security

- API keys are masked in responses
- CORS is configured for secure frontend communication
- Environment variables are used for initial key loading
- In production, use proper authentication and HTTPS

## Notes

- The backend runs on port 8000 by default
- The frontend Streamlit app runs on port 8501 by default
- Both can run simultaneously without interfering
- All features are backend-only with no UI changes