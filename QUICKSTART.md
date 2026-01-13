# QUICKSTART.md - Claude Code Setup Guide

## Overview

This guide will help you set up Claude Code with the Mastermind project context and begin development.

## Prerequisites

1. **Claude Code CLI** installed
   ```bash
   # Install Claude Code (if not already installed)
   npm install -g @anthropic-ai/claude-code
   ```

2. **GitHub Account** with repository access

3. **API Keys** (you'll need these ready):
   - OpenRouter API key
   - Supabase project credentials
   - Google Cloud service account (for Drive)

## Step 1: Create GitHub Repository

```bash
# Create new repository on GitHub
# Name: mastermind (or your preferred name)
# Visibility: Private (initially)

# Clone the repository
git clone https://github.com/brandnexus/mastermind.git
cd mastermind
```

## Step 2: Copy Project Files

Copy all the files from this package into your repository:

```
mastermind/
├── CLAUDE.md                    # Main Claude Code instructions
├── docs/
│   ├── PROJECT_CONTEXT.md       # Full project context
│   ├── ARCHITECTURE.md          # System architecture
│   ├── DATA_MODEL.md            # Database schema
│   ├── SUBAGENTS.md             # Subagent specifications
│   └── TASKS.md                 # Development tasks
└── QUICKSTART.md                # This file
```

## Step 3: Initialize Claude Code

```bash
# Navigate to project root
cd mastermind

# Start Claude Code
claude

# Claude Code will automatically read CLAUDE.md for project context
```

## Step 4: Verify Context Loading

When Claude Code starts, it should understand:
- The Mastermind project purpose
- The AI Accelerator program structure
- The technical architecture decisions
- The development tasks

Test by asking:
```
What is Mastermind and what are we building?
```

Claude should respond with context about the AI consulting platform.

## Step 5: Begin Development

Start with the first tasks from TASKS.md:

### Option A: Initialize Project Structure

```
Create the monorepo structure for Mastermind with:
- backend/ (Python/FastAPI)
- frontend/ (Next.js)
- Follow the structure defined in CLAUDE.md
```

### Option B: Create Database Migrations

```
Create Supabase migrations based on the schema in DATA_MODEL.md.
Start with the core tables: organizations, users, engagements, phases.
```

### Option C: Scaffold the Backend

```
Initialize the FastAPI backend with:
- Project structure from CLAUDE.md
- Basic configuration
- Health check endpoint
- Supabase client setup
```

## Project Context Files

### CLAUDE.md
The main instructions file. Claude Code reads this automatically. Contains:
- Project overview
- Architecture decisions
- Development commands
- Project structure
- Environment variables

### docs/PROJECT_CONTEXT.md
Complete context from our brainstorming session. Reference for:
- All architectural decisions and rationale
- AI Accelerator program details
- Open questions

### docs/ARCHITECTURE.md
System architecture diagrams and component details. Reference for:
- Component interactions
- Data flows
- Deployment architecture

### docs/DATA_MODEL.md
Complete Supabase schema specification. Reference for:
- Table definitions
- Relationships
- RLS policies
- Functions and triggers

### docs/SUBAGENTS.md
Subagent specifications for each phase. Reference for:
- Subagent purposes and capabilities
- System prompts
- Input/output schemas
- Model assignments

### docs/TASKS.md
Development task tracking. Reference for:
- Current phase tasks
- Task dependencies
- Progress tracking

## Common Claude Code Commands

### Task Execution
```
# Execute a specific task
Complete task 1.2.1: Initialize GitHub repository

# Ask for task breakdown
Break down the "LLM Council Implementation" task into subtasks

# Check task status
What tasks are completed in Phase 1?
```

### Code Generation
```
# Generate specific components
Create the FastAPI engagement router with CRUD operations

# Implement a feature
Implement the LLM Council orchestrator based on ARCHITECTURE.md

# Generate tests
Write unit tests for the Discovery Agent
```

### Documentation
```
# Update documentation
Update TASKS.md to mark task 1.1.1 as complete

# Generate API docs
Create OpenAPI documentation for the engagements API
```

### Debugging
```
# Investigate issues
The RAG retrieval is returning irrelevant results. Help me debug.

# Review code
Review the council orchestrator for potential issues
```

## Environment Setup

### Required Environment Variables

Create a `.env` file (not committed to git):

```bash
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key

# LLM APIs
OPENROUTER_API_KEY=your-openrouter-key

# Google Drive (path to service account JSON)
GOOGLE_SERVICE_ACCOUNT_JSON=/path/to/service-account.json

# Application
ENV=development
LOG_LEVEL=DEBUG
```

### Backend Setup (Python)

```bash
cd backend

# Install uv (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv sync

# Run development server
uv run python -m mastermind.main
```

### Frontend Setup (Node.js)

```bash
cd frontend

# Install pnpm (if not installed)
npm install -g pnpm

# Install dependencies
pnpm install

# Run development server
pnpm dev
```

## Tips for Working with Claude Code

### 1. Reference Documentation
```
Based on the schema in DATA_MODEL.md, create the Alembic migrations
```

### 2. Maintain Context
```
Looking at SUBAGENTS.md, implement the Discovery Agent class
```

### 3. Request Verification
```
Does this implementation align with the architecture in ARCHITECTURE.md?
```

### 4. Iterative Development
```
Let's implement this in steps:
1. First, create the base class
2. Then add the system prompt
3. Finally, implement the execution logic
```

### 5. Track Progress
```
Mark task 3.1.1 as complete and update TASKS.md
```

## Next Steps After Setup

1. **Week 1**: Complete Phase 1 (Architecture Finalization)
   - All documentation reviewed and finalized
   - Project structure initialized
   - Infrastructure scaffolding complete

2. **Week 2**: Complete Phase 2 (PRD & Specs)
   - Full PRD document
   - API specifications
   - UI wireframes

3. **Weeks 3-4**: Phase 3 (Foundation Build)
   - Database migrations
   - Backend scaffold
   - LLM Council implementation
   - RAG pipeline

4. **Weeks 5-6**: Phase 4 (First Vertical)
   - Ignite phase complete
   - Discovery Agent working
   - First deliverable generating

## Getting Help

If Claude Code seems to lose context or provides inconsistent responses:

1. **Re-read CLAUDE.md**:
   ```
   Please re-read the CLAUDE.md file to refresh your understanding of the project.
   ```

2. **Reference specific docs**:
   ```
   According to docs/DATA_MODEL.md, what tables do we need for the engagement tracking?
   ```

3. **Provide explicit context**:
   ```
   We're building Mastermind, an AI consulting platform. Based on our architecture...
   ```

## Support

- Project documentation: `docs/` directory
- Architecture questions: Reference `ARCHITECTURE.md`
- Data model questions: Reference `DATA_MODEL.md`
- Task tracking: Reference `TASKS.md`
