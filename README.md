# Tianshani Backend - Scalable FastAPI with LangGraph

This is a production-ready FastAPI project integrated with LangGraph.

## Features
- **FastAPI**: Modern, fast (high-performance) web framework.
- **LangGraph**: Stategraph-based AI agent orchestration.
- **Scalable Structure**: Modular routing and configuration.
- **Docker Ready**: Easy deployment with Docker and Docker Compose.

## Getting Started

### Prerequisites
- Python 3.10+
- OpenAI API Key

### Installation
1. Clone the repository.
2. Create a `.env` file from the template.
3. Install dependencies:
   ```bash
   pip install .
   ```

### Running the application
```bash
uvicorn app.main:app --reload
```

### Running with Docker
```bash
docker-compose up --build
```

### API Endpoints
- **GET /docs**: Swagger UI documentation.
- **POST /api/v1/agent/chat**: Send a message to the LangGraph agent.
