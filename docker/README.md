# Docker Deployment Guide

## Quick Start

### 1. Configure Environment

Copy the example environment file and fill in your AWS credentials:

```bash
cp .env.example .env
# Edit .env with your AWS credentials
```

Required variables:
- `AWS_ACCESS_KEY_ID`: Your AWS access key
- `AWS_SECRET_ACCESS_KEY`: Your AWS secret key
- `AWS_REGION`: AWS region (default: us-west-2)
- `BEDROCK_MODEL_ID`: Claude model ID

### 2. Build and Run

```bash
# Build and start the API
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build
```

The API will be available at: `http://localhost:8000`

### 3. Verify Deployment

```bash
# Check health
curl http://localhost:8000/health

# View API documentation
open http://localhost:8000/docs
```

## Usage

### Start an Optimization

```bash
curl -X POST http://localhost:8000/api/optimize \
  -H "Content-Type: application/json" \
  -d '{"max_iterations": 10}'
```

### Check Status

```bash
curl http://localhost:8000/api/optimize/{session_id}/status
```

### WebSocket Connection

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/{session_id}');
ws.onmessage = (event) => {
  console.log('Event:', JSON.parse(event.data));
};
```

## Management

```bash
# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Remove volumes (clears session data)
docker-compose down -v
```

## Production Considerations

1. **Environment Variables**: Never commit `.env` with real credentials
2. **Persistent Data**: Session data is stored in `../data` volume
3. **Scaling**: Current setup uses in-memory session manager (single instance only)
   - For multi-instance deployment, implement Redis-backed session storage
4. **Security**: Add authentication/API keys for production use
