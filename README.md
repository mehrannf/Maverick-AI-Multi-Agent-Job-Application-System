# 🚀 Maverick AI: Intelligent Job Application Automation Agent

> **Transform 30-minute job applications into 5-minute automated workflows with AI-powered CV tailoring and personalized cover letter generation.**

Maverick AI is an intelligent multi-agent system built with Google Agent Development Kit (ADK) that automates the job application process. Simply provide a job description, and the system generates a tailored CV, personalized cover letter, and professional email in under 5 minutes.

## 🎯 Problem Statement

Job applications are time consuming. For each position, you need to:
- Customize your CV to match company requirements
- Write a new, personalized cover letter
- Send a personalized email to the recruiter

This process takes **30 to 40 minutes per application**. When applying to 30 positions daily, that's **15-20 hours per day** an unsustainable amount of time.

## ✨ Solution

Maverick AI automates this entire process using specialized AI agents:

1. **Job Analyzer Agent** - Analyzes job descriptions and calculates fit scores
2. **CV Tailoring Agent** - Customizes your resume for each position
3. **Cover Letter Agent** - Generates personalized cover letters
4. **Email Composer Agent** - Creates professional emails to recruiters
5. **Orchestrator Agent** - Coordinates all agents efficiently

**Result**: Reduce application time from 30-40 minutes to **under 5 minutes** (85-90% time reduction).

## 📊 Value Proposition

### Time Savings
- **Before**: 30-40 minutes per application
- **After**: Less than 5 minutes per application
- **Time saved**: 25-35 minutes per application
- **For 30 applications/day**: Saves 7.5-8-5 hours per day

### Quality Improvement
- ✅ ATS-optimized CVs that pass applicant tracking systems
- ✅ Consistent, professional formatting across all documents
- ✅ Personalized content that matches job requirements
- ✅ Reduced human error and oversight

### Scalability
- Apply to more positions without sacrificing quality
- Maintain personalized touch at scale
- Focus energy on interviews rather than applications

## 🏗️ Architecture

Maverick AI uses a **multi-agent orchestration system** built with Google Agent Development Kit (ADK).

### Core Agents

1. **Orchestrator Agent** - Coordinates all agents, manages workflows, handles error recovery
2. **Job Analyzer Agent** - Parses job descriptions, extracts requirements, calculates fit scores
3. **CV Tailoring Agent** - Analyzes CV sections and tailors content while maintaining structure
4. **Cover Letter Agent** - Generates personalized cover letters using templates
5. **Email Composer Agent** - Creates professional emails to recruiters
6. **Profile Manager Agent** - Manages user profiles, CVs, and LinkedIn data
7. **Template Manager Agent** - Handles CV, cover letter, and email templates
8. **CV/Cover Letter Analyzer Agent** - Analyzes document structure and content quality

### System Architecture

```
User Input (Job Description)
         ↓
   Orchestrator Agent
         ↓
    ┌────┴────┐
    ↓         ↓
Job Analyzer  Profile Manager
    ↓         ↓
    └────┬────┘
         ↓
    ┌────┴────┐
    ↓         ↓
CV Tailoring  Template Manager
    ↓         ↓
    └────┬────┘
         ↓
    ┌────┴────┐
    ↓         ↓
Cover Letter  Email Composer
    ↓         ↓
    └────┬────┘
         ↓
   PDF Generator
         ↓
   Final Output
```

### Technical Features

#### ✅ Multi-Agent System
- **Sequential Agents**: Job analysis → CV tailoring → Cover letter → Email
- **Parallel Agents**: CV and cover letter generation run in parallel
- **Orchestrator Pattern**: Central coordinator for all agents

#### ✅ Sessions & Memory
- **InMemorySessionService**: Manages chat sessions and conversation state
- **Memory Bank**: Long-term storage of user profiles, CVs, templates
- **Context Compaction**: Optimizes token usage

#### ✅ Tools
- **Custom Tools**: Job parser, PDF generator, template renderer
- **Built-in Tools**: Google Search integration
- **MCP Tools**: Model Context Protocol for agent communication

#### ✅ Observability
- **Logging**: Comprehensive operation logs
- **Tracing**: Request tracing across agents
- **Metrics**: Token usage, response times, success rates

#### ✅ Agent Evaluation
- Fit score calculation for job matches
- Document quality analysis
- ATS optimization scoring

#### ✅ A2A Protocol
- Agent-to-Agent communication protocol
- Structured message passing
- Workflow coordination

#### ✅ Long-Running Operations
- Async processing for document generation
- Pause/resume capabilities
- Background job processing

## 🛠️ Technology Stack

- **Backend**: FastAPI (Python 3.11+)
- **AI Framework**: Google Agent Development Kit (ADK)
- **LLM**: Google Gemini Pro
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Next.js 14 (React, TypeScript)
- **Deployment**: Google Cloud Run (Backend), Vercel (Frontend)

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- Google API key for Gemini ([Get one here](https://makersuite.google.com/app/apikey))

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create `.env` file:**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your Google API key:
   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   GEMINI_MODEL=gemini-pro
   JWT_SECRET_KEY=your-secret-key-change-in-production-min-32-chars
   ```

5. **Initialize database:**
   ```bash
   python init_db.py
   ```

6. **Run the server:**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

   The API will be available at `http://localhost:8000`
   API documentation at `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Create `.env.local` file:**
   ```bash
   cp .env.example .env.local
   ```
   
   Edit `.env.local`:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Run the development server:**
   ```bash
   npm run dev
   ```

5. **Open your browser:**
   Navigate to `http://localhost:3000`

## 📁 Project Structure

```
.
├── backend/                    # FastAPI backend
│   ├── agents/                 # Agent definitions (ADK)
│   │   ├── orchestrator_agent.py
│   │   ├── job_analyzer_agent.py
│   │   ├── cv_tailoring_agent.py
│   │   ├── cover_letter_agent.py
│   │   └── ...
│   ├── utils/                  # Utility modules
│   │   ├── orchestrator.py     # Agent orchestration
│   │   ├── memory_bank.py      # Long-term memory
│   │   ├── observability.py    # Logging & tracing
│   │   └── ...
│   ├── main.py                 # FastAPI application
│   ├── models.py               # Database models
│   ├── config.py               # Configuration
│   └── requirements.txt        # Python dependencies
├── frontend/                   # Next.js frontend
│   ├── app/                    # Next.js app directory
│   ├── components/             # React components
│   ├── utils/                  # Utility functions
│   └── package.json            # Node dependencies
├── e2e/                        # End-to-end tests
├── README.md                   # This file
├── SUBMISSION_WRITEUP.md       # Detailed project writeup
└── DEPLOYMENT_GUIDE.md         # Deployment instructions
```

## 🔧 API Endpoints

### Chat & Sessions
- `POST /chat` - Send message, get AI response (streaming)
- `GET /api/sessions` - List all chat sessions
- `GET /api/sessions/{id}` - Get session with messages
- `POST /api/sessions` - Create new session
- `PUT /api/sessions/{id}` - Update session title
- `DELETE /api/sessions/{id}` - Delete session

### Job Applications
- `POST /api/job-applications/generate` - Generate application package (CV, cover letter, email)
- `GET /api/job-applications` - List all job applications
- `GET /api/job-applications/{id}` - Get specific application

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/me` - Get current user

### Health
- `GET /health` - Health check endpoint

See `http://localhost:8000/docs` for interactive API documentation.

## 🔒 Security

**⚠️ IMPORTANT**: Never commit API keys or secrets to the repository.

- All sensitive data is stored in `.env` files (gitignored)
- JWT tokens for authentication
- Environment variables for all configuration
- See `.gitignore` for excluded files

## 📚 Documentation

- **[SUBMISSION_WRITEUP.md](SUBMISSION_WRITEUP.md)** - Complete project writeup with architecture details
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - Detailed deployment instructions
- **[backend/README.md](backend/README.md)** - Backend-specific documentation

## 🚢 Deployment

The application can be deployed to:

- **Backend**: Google Cloud Run
- **Frontend**: Vercel

See `DEPLOYMENT_GUIDE.md` for step-by-step deployment instructions.

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

### E2E Tests
```bash
cd e2e
npm install
npx playwright test
```

## 📈 Project Journey

### Initial Vision
I originally thought 15 days would be enough time to complete this project. However, as I began implementing, I discovered the project's potential was much larger than initially anticipated.

### Scope Adjustment
Midway through development, I made the strategic decision to focus on the two core features that deliver the most value:
1. **CV Generation**: Automated CV tailoring for specific job positions
2. **Cover Letter Generation**: Personalized cover letter creation

### Future Vision
Maverick AI has a bright and promising future. In the long term, I envision it growing into a full startup with a subscription-based platform where job candidates can:
- Generate tailored applications automatically
- Integrate with LinkedIn and other job platforms
- Automatically apply for jobs
- Send personalized emails to recruiters
- Access advanced analytics and insights

## 🎓 Capstone Project

This project was submitted for the **Google AI Agents Intensive Capstone Project** (Nov 10-14, 2025).

- **Track**: Concierge Agents
- **Submission Date**: December 1, 2025
- **Features**: Multi-agent system, sessions & memory, tools, observability, agent evaluation, A2A protocol

## 💻 Code Quality

- ✅ **Comprehensive Comments**: All code includes detailed comments
- ✅ **Type Hints**: Full type annotations for better clarity
- ✅ **Error Handling**: Robust error handling throughout
- ✅ **Security**: No API keys or passwords in code
- ✅ **Modular Design**: Clean separation of concerns

## 🤝 Contributing

This is a capstone project submission. For questions or feedback, please open an issue.

**Note**: This project is a personal capstone submission. All rights, copyright, and intellectual property belong to the project owner. Privacy is of utmost importance—please respect the project's privacy and do not use, modify, or distribute this code without explicit permission.

## 📄 License

**All Rights Reserved**

This project and all associated code, documentation, and intellectual property are the exclusive property of the project owner. All copyrights, trademarks, and other intellectual property rights are reserved.

This project is part of an educational capstone submission. Unauthorized use, reproduction, distribution, or modification of any part of this project is strictly prohibited without prior written permission from the owner.

**Privacy Notice**: This project handles sensitive user data including CVs, cover letters, and personal information. Privacy and data protection are fundamental principles of this project. Any use of this code must comply with applicable privacy laws and regulations.

## 🙏 Acknowledgments

- Google AI Agents Intensive Course
- Google Agent Development Kit (ADK)
- FastAPI and Next.js communities

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org/)
[![Google ADK](https://img.shields.io/badge/Google%20ADK-1.19+-orange.svg)](https://github.com/google/adk)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📊 Results

- **Time Saved**: 25-35 minutes per application
- **Quality**: ATS-optimized, personalized documents
- **Scale**: Apply to 30+ positions daily with consistent quality
- **Efficiency**: 85-90% reduction in application time

---

**Built with ❤️ using Google Agent Development Kit (ADK)**
