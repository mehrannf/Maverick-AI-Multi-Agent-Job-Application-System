# Backend - FastAPI + Google ADK

FastAPI backend using Google Agent Development Kit (ADK) for the Q&A chat application.

## Quick Start

1. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```
   This installs `google-adk` for agent-based AI interactions.

2. **Create `.env` file:**
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

3. **Run server:**
   ```powershell
   uvicorn main:app --reload --port 8000
   ```

4. **Test:** Visit http://localhost:8000/docs

## Files

- `main.py` - FastAPI application with ADK Runner
- `agents/qa_agent.py` - ADK agent definition
- `config.py` - Configuration management (system message, API keys, ADK settings)
- `requirements.txt` - Python dependencies (includes google-adk)
- `Dockerfile` - For Cloud Run deployment
- `SETUP.md` - Detailed setup instructions
- `TROUBLESHOOTING.md` - Common issues and solutions

## API Endpoints

- `POST /chat` - Send message, get AI response
- `GET /health` - Health check

## Configuration

Edit `config.py` to change the system message, or set `SYSTEM_MESSAGE` in `.env`.

## See Also

- `../docs/02-backend-setup.md` - Detailed backend explanation
- `../docs/04-integration.md` - Frontend-backend integration
- `../docs/05-deployment.md` - Deployment guide

