# ACW v2 Frontend

Modern React + TypeScript frontend for the ACW v2 CFD Optimization Agent.

## Features

- **Real-time Progress Tracking** - WebSocket streaming of optimization events
- **Interactive Visualizations** - Convergence plots with Recharts
- **Responsive Design** - Mobile-first UI with Tailwind CSS
- **Type-safe API Client** - Full TypeScript integration with backend
- **Error Handling** - Comprehensive error boundaries and user feedback

## Technology Stack

| Technology | Purpose |
|-----------|---------|
| React 18 | UI framework |
| TypeScript | Type safety |
| Vite | Build tool |
| Tailwind CSS | Styling |
| Recharts | Data visualization |
| WebSocket API | Real-time communication |

## Quick Start

### Development

```bash
# Install dependencies
npm install

# Start dev server (localhost:5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Docker

```bash
# Build frontend Docker image
docker build -t acw-v2-frontend .

# Run container
docker run -p 80:80 acw-v2-frontend

# Or use docker-compose (from project root)
cd ../docker
docker-compose up --build
```

## Environment Variables

Create a `.env` file (copy from `.env.example`):

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```

## API Integration

The frontend communicates with the backend via:

**REST API** (HTTP)
- `POST /api/optimize` - Start optimization
- `GET /api/optimize/{id}/status` - Get status
- `GET /api/optimize/{id}/history` - Get history
- `GET /api/optimize/{id}/best` - Get best design
- `DELETE /api/optimize/{id}` - Stop optimization

**WebSocket** (WS)
- `ws://localhost:8000/ws/{session_id}` - Real-time events

## License

MIT
