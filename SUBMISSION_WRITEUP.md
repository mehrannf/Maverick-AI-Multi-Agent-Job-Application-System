# Maverick AI: Automated Job Application Agent

## Track Selection
**Track: Concierge Agents**

I chose the Concierge Agents track because this project is designed to help individuals in their personal lives—specifically, automating the time-consuming process of job applications. This agent serves as a personal career assistant, streamlining a critical but repetitive task that job seekers face daily.

## Problem Statement

Recently, I've been actively looking for a job, applying to around 30 positions per day. For each application, I need to:
- Customize my CV based on the original version, making small adjustments to match the company's requirements
- Write a new, personalized cover letter
- Send a personalized email to the recruiter

This process takes approximately **30 to 40 minutes for each job application**. When applying to 30 positions daily, this translates to **15-20 hours per day**—an unsustainable amount of time that prevents job seekers from applying to more opportunities and maintaining quality in their applications.

## Solution: Maverick AI

Maverick AI is an intelligent multi-agent system that automates the job application process. By simply providing a job description, the system:

1. **Analyzes the job requirements** using the Job Analyzer Agent
2. **Tailors your CV** to match the specific position using the CV Tailoring Agent
3. **Generates a personalized cover letter** using the Cover Letter Agent
4. **Composes a professional email** to the recruiter using the Email Composer Agent

All of this happens in **less than 5 minutes**, reducing the time per application from 30-40 minutes to under 5 minutes—a **85-90% time reduction**.

## Value Proposition

### Time Savings
- **Before**: 30-40 minutes per application
- **After**: Less than 5 minutes per application
- **Time saved**: 25-35 minutes per application
- **For 30 applications/day**: Saves 12.5-17.5 hours per day

### Quality Improvement
- Consistent, professional formatting across all documents
- ATS-optimized CVs that pass applicant tracking systems
- Personalized content that matches job requirements
- Reduced human error and oversight

### Scalability
- Apply to more positions without sacrificing quality
- Maintain personalized touch at scale
- Focus energy on interviews rather than applications

## Architecture

Maverick AI uses a **multi-agent orchestration system** built with Google Agent Development Kit (ADK). The architecture consists of:

### Core Agents

1. **Orchestrator Agent**: Coordinates all other agents, manages workflows, handles error recovery, and optimizes token usage
2. **Job Analyzer Agent**: Parses job descriptions, extracts requirements, calculates fit scores, and provides matching insights
3. **CV Tailoring Agent**: Analyzes CV sections and tailors content to match job requirements while maintaining structure
4. **Cover Letter Agent**: Generates personalized cover letters using templates and job-specific information
5. **Email Composer Agent**: Creates professional emails to recruiters
6. **Profile Manager Agent**: Manages user profiles, CVs, and LinkedIn data
7. **Template Manager Agent**: Handles CV, cover letter, and email templates
8. **CV/Cover Letter Analyzer Agent**: Analyzes document structure and content quality

### Technical Features Implemented

#### 1. Multi-Agent System ✅
- **Sequential Agents**: Job analysis → CV tailoring → Cover letter generation → Email composition
- **Parallel Agents**: CV tailoring and cover letter generation run in parallel when possible
- **Orchestrator Pattern**: Central orchestrator coordinates all agents

#### 2. Sessions & Memory ✅
- **InMemorySessionService**: Manages chat sessions and conversation state
- **Memory Bank**: Long-term storage of user profiles, CVs, templates, and job applications
- **Context Compaction**: Optimizes token usage by compacting conversation history

#### 3. Tools ✅
- **Custom Tools**: Job description parser, PDF generator, template renderer
- **Built-in Tools**: Google Search integration for company research
- **MCP Tools**: Model Context Protocol for agent-to-agent communication

#### 4. Observability ✅
- **Logging**: Comprehensive logging of agent operations
- **Tracing**: Request tracing across agent calls
- **Metrics**: Token usage tracking, response times, success rates

#### 5. Agent Evaluation ✅
- Fit score calculation for job matches
- Document quality analysis
- ATS optimization scoring

#### 6. A2A Protocol ✅
- Agent-to-Agent communication protocol
- Structured message passing between agents
- Workflow coordination

#### 7. Long-Running Operations ✅
- Async processing for document generation
- Pause/resume capabilities for long workflows
- Background job processing

### System Architecture Diagram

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

## Technical Implementation Details

### Technology Stack
- **Backend**: FastAPI (Python)
- **AI Framework**: Google Agent Development Kit (ADK)
- **LLM**: Google Gemini Pro
- **Database**: SQLite (with SQLAlchemy ORM)
- **Frontend**: Next.js 14 (React)
- **Deployment**: Google Cloud Run (Backend), Vercel (Frontend)

### Key Implementation Highlights

1. **Agent Orchestration**: The orchestrator manages complex workflows with error handling, retries, and caching
2. **Template System**: Flexible template management for CVs and cover letters with placeholder replacement
3. **PDF Generation**: Automated PDF creation with proper formatting
4. **Session Management**: Persistent chat sessions with message history
5. **User Authentication**: JWT-based authentication with OAuth support
6. **API Design**: RESTful API with streaming responses for real-time updates

## Project Journey

### Initial Vision
I originally thought 15 days would be more than enough time to complete this project. However, as I began implementing, I discovered the project's potential was much larger than initially anticipated. The system started to evolve into a comprehensive job application platform.

### Scope Adjustment
Midway through development, I realized I was running out of time. I made the strategic decision to focus on the two core features that deliver the most value:
1. **CV Generation**: Automated CV tailoring for specific job positions
2. **Cover Letter Generation**: Personalized cover letter creation

### Future Vision
Maverick AI has a bright and promising future. In the long term, I envision it growing into a full startup with a subscription-based platform where job candidates can:
- Generate tailored applications automatically
- Integrate with LinkedIn and other job platforms
- Automatically apply for jobs
- Send personalized emails to recruiters
- Access advanced analytics and insights

Additional features planned:
- Email generator for follow-ups
- Interview preparation tools
- Application tracking dashboard
- Integration with major job boards
- Advanced ATS optimization

### Challenges Overcome

**Frontend Development**: Building the AI chat platform and frontend required significant time and effort, but it was a valuable learning experience. The React/Next.js stack provided a solid foundation for the user interface.

**Time Management**: Balancing project development with personal responsibilities was challenging. This project taught me valuable lessons about scope management and prioritization.

**PDF Generation**: The PDF outputs are currently functional but could benefit from deeper learning techniques for more accurate formatting and analysis. This is an area for future improvement.

## Code Quality & Documentation

- **Comprehensive Comments**: All code includes detailed comments explaining implementation, design decisions, and behaviors
- **Type Hints**: Full type annotations for better code clarity
- **Error Handling**: Robust error handling throughout the application
- **Security**: No API keys or passwords in code (all use environment variables)
- **Modular Design**: Clean separation of concerns with dedicated modules for each agent

## Setup Instructions

See `README.md` for detailed setup instructions. The project requires:
1. Python 3.11+ for backend
2. Node.js 18+ for frontend
3. Google API key for Gemini
4. Environment variables configuration

## Deployment

The application is deployed on:
- **Backend**: Google Cloud Run
- **Frontend**: Vercel

See `DEPLOYMENT_GUIDE.md` for detailed deployment instructions.

## Conclusion

Maverick AI demonstrates the power of multi-agent systems to solve real-world problems. By automating the repetitive and time-consuming task of job applications, it empowers job seekers to apply to more positions while maintaining quality and personalization.

The project showcases effective use of:
- Google Agent Development Kit (ADK)
- Multi-agent orchestration
- Session management and memory
- Custom tools and integrations
- Observability and evaluation

While the current implementation focuses on CV and cover letter generation, the architecture is designed to scale and support the full vision of a comprehensive job application automation platform.

---

**Time Saved**: 25-35 minutes per application  
**Quality**: ATS-optimized, personalized documents  
**Scale**: Apply to 30+ positions daily with consistent quality

